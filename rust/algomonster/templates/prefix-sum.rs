//! AlgoMonster template — Prefix Sum
//! https://algo.monster/templates (choose "Prefix Sum", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn build_prefix_sum(arr: &[i32]) -> Vec<i32> {
    let n = arr.len();
    let mut prefix_sum = vec![0; n];
    prefix_sum[0] = arr[0];
    for i in 1..n {
        prefix_sum[i] = prefix_sum[i - 1] + arr[i];
    }
    prefix_sum
}

// Query sum of range [left, right] (inclusive)
fn query_range(prefix_sum: &[i32], left: usize, right: usize) -> i32 {
    if left == 0 {
        return prefix_sum[right];
    }
    prefix_sum[right] - prefix_sum[left - 1]
}
