//! AlgoMonster template — Sliding Window (Fixed Size)
//! https://algo.monster/templates (choose "Sliding Window (Fixed Size)", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn sliding_window_fixed(input: &[T], window_size: usize) -> W {
    let mut ans = window = &input[0..window_size];
    for right in window_size..input.len() {
        let left = right - window_size;
        remove input[left] from window
        append input[right] to window
        ans = optimal(ans, window);
    }
    ans
}
