use std::{
    io::{BufRead, BufReader, Write},
    process::{Child, Command, Stdio},
    sync::Mutex,
};
use tauri::{Emitter, Manager};

struct Worker(Mutex<Child>);
#[tauri::command]
fn dispatch(worker: tauri::State<'_, Worker>, packet: serde_json::Value) -> Result<(), String> {
    let mut child = worker.0.lock().map_err(|_| "Runtime unavailable")?;
    let pipe = child.stdin.as_mut().ok_or("Runtime closed")?;
    writeln!(pipe, "{}", packet)
        .and_then(|_| pipe.flush())
        .map_err(|_| "Runtime disconnected".into())
}
fn main() {
    tauri::Builder::default()
        .setup(|app| {
            let bundle = std::env::current_exe()?.with_file_name("runtime");
            let python = if bundle.is_dir() {
                bundle.join("bin/python3")
            } else {
                std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
                    .join("../../.venv/bin/python")
            };
            let mut worker = Command::new(python)
                .args(["-I", "-B", "-u", "-m", "rivet.desktop"])
                .stdin(Stdio::piped())
                .stdout(Stdio::piped())
                .spawn()?;
            let reader = BufReader::new(worker.stdout.take().unwrap());
            let handle = app.handle().clone();
            std::thread::spawn(move || {
                for line in reader.lines().map_while(Result::ok) {
                    if let Ok(value) = serde_json::from_str::<serde_json::Value>(&line) {
                        let _ = handle.emit("rivet", value);
                    }
                }
                let _ = handle.emit("rivet", serde_json::json!({"kind":"disconnected"}));
            });
            app.manage(Worker(Mutex::new(worker)));
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![dispatch])
        .on_window_event(|w, e| {
            if matches!(e, tauri::WindowEvent::Destroyed) {
                if let Some(worker) = w.try_state::<Worker>() {
                    if let Ok(mut child) = worker.0.lock() {
                        child.stdin.take();
                    }
                }
            }
        })
        .run(tauri::generate_context!())
        .expect("Cannot launch Rivet");
}
