//! Windows 7 compatibility shim for the legacy `win7-legacy` build.
//!
//! miniquad calls `GetDpiForMonitor` from `api-ms-win-shcore-scaling-l1-1-1.dll`
//! during startup. That DLL does not exist on Windows 7, so the loader stops
//! with "the program can't start because ... is missing" before `main` runs.
//!
//! Defining the symbol here resolves the call inside the executable, so the
//! import disappears from the import table. The stub reports 96 DPI, which is
//! 100% scaling, the normal setting on the machines this build targets.
//!
//! Only build with `--features win7-legacy`; the normal Windows build keeps
//! real DPI support.

use std::ffi::c_void;

/// `S_OK`. miniquad asserts on a failed `HRESULT`, so this must succeed.
const S_OK: i32 = 0;

/// `MONITOR_DPI_TYPE::MDT_EFFECTIVE_DPI`.
const MDT_EFFECTIVE_DPI: i32 = 0;

/// Stand-in for `shcore!GetDpiForMonitor` that never leaves the process.
///
/// # Safety
/// The pointers must be null or point to a writable `u32`, as in the Win32
/// contract for this function.
#[no_mangle]
pub unsafe extern "system" fn GetDpiForMonitor(
    _monitor: *mut c_void,
    dpi_type: i32,
    dpi_x: *mut u32,
    dpi_y: *mut u32,
) -> i32 {
    debug_assert_eq!(dpi_type, MDT_EFFECTIVE_DPI);
    let _ = dpi_type;
    if !dpi_x.is_null() {
        *dpi_x = 96;
    }
    if !dpi_y.is_null() {
        *dpi_y = 96;
    }
    S_OK
}
