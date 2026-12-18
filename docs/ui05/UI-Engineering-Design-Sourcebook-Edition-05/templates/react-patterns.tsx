"use client";

// React 19 leaf module: import individual interactive components from a server
// route (when using RSC) or client app. Do not place this directive on the root
// layout just to animate a small widget. React 19 supports ref as a prop.
// Choose ONE primitive system in production. Both are imported here only to
// demonstrate their different composition APIs. No library migration is implied.
import { useState, type ComponentPropsWithRef, type ReactNode } from "react";
import * as RadixDialog from "@radix-ui/react-dialog";
import { Dialog as BaseDialog } from "@base-ui/react/dialog";
import { AnimatePresence, MotionConfig, motion, useReducedMotion } from "motion/react";

export function ActionButton({ ref, className, type = "button", ...props }: ComponentPropsWithRef<"button">) {
  return <button {...props} ref={ref} type={type} className={["ui-button", className].filter(Boolean).join(" ")} />;
}

export function ExpandableDetails({ children, label = "Details" }: { children: ReactNode; label?: string }) {
  return <MotionConfig reducedMotion="user"><DetailsLeaf label={label}>{children}</DetailsLeaf></MotionConfig>;
}

function DetailsLeaf({ children, label }: { children: ReactNode; label: string }) {
  const [open, setOpen] = useState(false);
  const reduce = useReducedMotion();
  // Only a decorative status indicator animates. The real disclosure content
  // is immediately accessible/hidden according to native semantics. No exiting
  // interactive content is left in the tab order by AnimatePresence.
  return (
    <details open={open} onToggle={(e) => setOpen(e.currentTarget.open)}>
      <summary>
        {label}{" "}
        <span aria-hidden="true" style={{ display: "inline-flex" }}>
          <AnimatePresence initial={false} mode="wait">
            <motion.span
              key={open ? "open" : "closed"}
              initial={reduce ? false : { opacity: 0, y: -2 }}
              animate={{ opacity: 1, y: 0 }}
              exit={reduce ? { opacity: 1 } : { opacity: 0, y: 2 }}
              transition={{ duration: reduce ? 0 : 0.12 }}
            >{open ? "−" : "+"}</motion.span>
          </AnimatePresence>
        </span>
      </summary>
      <div>{children}</div>
    </details>
  );
}

// Radix: asChild clones one ref-forwarding element. Preserve the primitive's
// event handlers, accessibility attributes and ref; avoid nested buttons.
export function RadixDialogExample() {
  return (
    <RadixDialog.Root>
      <RadixDialog.Trigger asChild>
        <ActionButton data-qa-dialog-trigger="radix">Open Radix details</ActionButton>
      </RadixDialog.Trigger>
      <RadixDialog.Portal>
        <RadixDialog.Overlay className="ui-overlay" />
        <RadixDialog.Content className="ui-dialog" data-qa-dialog="radix">
          <RadixDialog.Title>Radix details</RadixDialog.Title>
          <RadixDialog.Description>This dialog uses asChild composition.</RadixDialog.Description>
          <RadixDialog.Close asChild><ActionButton>Close</ActionButton></RadixDialog.Close>
        </RadixDialog.Content>
      </RadixDialog.Portal>
    </RadixDialog.Root>
  );
}

// Base UI: render accepts an element (or function); forward all merged props
// and refs. Dialog.Popup is the modal surface, not Radix's Dialog.Content.
export function BaseDialogExample() {
  return (
    <BaseDialog.Root>
      <BaseDialog.Trigger render={<ActionButton data-qa-dialog-trigger="base" />}>
        Open Base UI details
      </BaseDialog.Trigger>
      <BaseDialog.Portal>
        <BaseDialog.Backdrop className="ui-overlay" />
        <BaseDialog.Popup className="ui-dialog" data-qa-dialog="base">
          <BaseDialog.Title>Base UI details</BaseDialog.Title>
          <BaseDialog.Description>This dialog uses the render prop.</BaseDialog.Description>
          <BaseDialog.Close render={<ActionButton />}>Close</BaseDialog.Close>
        </BaseDialog.Popup>
      </BaseDialog.Portal>
    </BaseDialog.Root>
  );
}

// Comparison for a development fixture; choose one example for the real product.
export function CompositionComparison() {
  return <div className="flex flex-wrap items-center gap-3"><RadixDialogExample /><BaseDialogExample /></div>;
}

// Optional responsive shell wiring. Use a single primitive family; here Radix.
// Pass id-safe, stateless navigation links/inspector content; if either contains
// forms, hoist their state into the owning feature before rendering in a drawer.
// Do not reuse IDs across desktop and drawer instances; generate scoped IDs.
function ResponsiveDrawer({ kind, label, children }: { kind: "nav" | "inspector"; label: string; children: ReactNode }) {
  return (
    <RadixDialog.Root>
      <RadixDialog.Trigger asChild>
        <ActionButton className={`workspace-trigger workspace-trigger--${kind}`} data-qa-dialog-trigger={`workspace-${kind}`}>{label}</ActionButton>
      </RadixDialog.Trigger>
      <RadixDialog.Portal>
        <RadixDialog.Overlay className="ui-overlay" />
        <RadixDialog.Content className={`workspace-drawer workspace-drawer--${kind}`} data-qa-dialog={`workspace-${kind}`}>
          <div className="workspace-drawer-header">
            <RadixDialog.Title>{label}</RadixDialog.Title>
            <RadixDialog.Close asChild><ActionButton>Close</ActionButton></RadixDialog.Close>
          </div>
          <RadixDialog.Description className="sr-only">{kind === "nav" ? "Application navigation" : "Contextual information"}</RadixDialog.Description>
          <div className="workspace-drawer-body">{children}</div>
        </RadixDialog.Content>
      </RadixDialog.Portal>
    </RadixDialog.Root>
  );
}

export function WorkspaceShell({ title, navigation, inspector, children }: { title: string; navigation: ReactNode; inspector?: ReactNode; children: ReactNode }) {
  return (
    <div className="workspace" data-inspector={inspector == null ? "none" : "present"}>
      <a href="#workspace-main" className="workspace-skip">Skip to content</a>
      <header className="workspace-header">
        <ResponsiveDrawer kind="nav" label="Navigation">{navigation}</ResponsiveDrawer>
        <h1 className="workspace-title">{title}</h1>
        {inspector != null && <ResponsiveDrawer kind="inspector" label="Details">{inspector}</ResponsiveDrawer>}
      </header>
      <aside className="workspace-sidebar"><nav aria-label="Primary navigation">{navigation}</nav></aside>
      <main id="workspace-main" className="workspace-main" tabIndex={-1}>{children}</main>
      {inspector != null && <aside className="workspace-inspector" aria-label="Details">{inspector}</aside>}
    </div>
  );
}
