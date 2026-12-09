//! AlgoMonster template — Two Pointers (Same Direction)
//! https://algo.monster/templates (choose "Two Pointers (Same Direction)", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn two_pointers_same(arr: &[i32]) {
    let mut slow = 0;
    let mut fast = 0;
    while fast < arr.len() {
        // Process current elements
        let current = process(arr[slow], arr[fast]);

        // Update pointers based on condition
        if condition(arr[slow], arr[fast]) {
            slow += 1;
        }

        // Fast pointer always moves forward
        fast += 1;
    }
}
