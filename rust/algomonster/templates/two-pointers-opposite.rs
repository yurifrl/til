//! AlgoMonster template — Two Pointers (Opposite Direction)
//! https://algo.monster/templates (choose "Two Pointers (Opposite Direction)", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn two_pointers_opposite(arr: &[i32]) {
    let mut left = 0;
    let mut right = arr.len() - 1;
    while left < right {
        // Process current elements
        let current = process(arr[left], arr[right]);

        // Update pointers based on condition
        if condition(arr[left], arr[right]) {
            left += 1;
        } else {
            right -= 1;
        }
    }
}
