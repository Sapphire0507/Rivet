process.env.QA_ROUTES ??= "/examples/dispatch.html"; process.env.QA_DIALOG_REQUIRED_ROUTES ??= "/examples/dispatch.html";
import {defineConfig} from '@playwright/test';
export default defineConfig({
 workers:2,timeout:20000, use:{baseURL:'http://127.0.0.1:4317',launchOptions:{executablePath:process.env.CHROME}},
 webServer:{command:'python3 -m http.server 4317 --bind 127.0.0.1',port:4317},
});
