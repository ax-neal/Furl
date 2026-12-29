//! Windows around the app: its window, Explorer, drag and drop, screen readers.
pub mod accessibility;
pub mod drag_drop;
pub mod explorer;
pub mod old_copy;
pub mod package;
pub mod platform;
pub mod processes;
pub mod selection;
pub mod window;

/// Without a console of its own the test program would have Windows open a window for every console program that a test starts, see `main.rs`.
#[test]
fn tests_have_a_console() {
    assert_ne!(unsafe { windows::Win32::System::Console::GetConsoleCP() }, 0);
}
