//! AlgoMonster template — Sliding Window Flexible - Shortest
//! https://algo.monster/templates (choose "Sliding Window Flexible - Shortest", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn sliding_window_flexible_shortest(input: &[T]) -> W {
    initialize window, ans
    let mut left = 0;
    for right in 0..input.len() {
        append input[right] to window
        while valid(window) {
            ans = min(ans, window);   // window is guaranteed to be valid here
            remove input[left] from window
            left += 1;
        }
    }
    ans
}
