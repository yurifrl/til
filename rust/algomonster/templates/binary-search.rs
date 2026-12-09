//! AlgoMonster template — Binary Search
//! https://algo.monster/templates (choose "Binary Search", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn binary_search(arr: &[i32], target: i32) -> i32 {
    let mut left = 0i32;
    let mut right = arr.len() as i32 - 1;
    let mut first_true_index = -1;
    while left <= right {
        let mid = left + (right - left) / 2;
        if feasible(mid) {
            first_true_index = mid;
            right = mid - 1;
        } else {
            left = mid + 1;
        }
    }
    first_true_index
}
