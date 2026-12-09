//! AlgoMonster template — Sliding Window Flexible - Longest
//! https://algo.monster/templates (choose "Sliding Window Flexible - Longest", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn sliding_window_flexible_longest(input: &[T]) -> W {
    initialize window, ans
    let mut left = 0;
    for right in 0..input.len() {
        append input[right] to window
        while invalid(window) {
            remove input[left] from window
            left += 1;
        }
        ans = max(ans, window);       // window is guaranteed to be valid here
    }
    ans
}
