//! AlgoExpert — algoexpert/two-number-sum
//! https://www.algoexpert.io/questions/two-number-sum
//!
//! run:  cargo run --bin algoexpert_two-number-sum
//! test: cargo test --bin algoexpert_two-number-sum

// # Prompt
//
// Write a function that takes in a non-empty array of distinct integers and an
// integer representing a target sum. If any two numbers in the input array sum
// up to the target sum, the function should return them in an array, in any
// order. If no two numbers sum up to the target sum, the function should return
// an empty array.
//
// Note that the target sum has to be obtained by summing two different integers
// in the array; you can't add a single integer to itself in order to obtain the
// target sum.
//
// You can assume that there will be at most one pair of numbers summing up to
// the target sum.

// # Sample Input
//
// array = [3, 5, -4, 8, 11, 1, -1, 6]
// targetSum = 10

// # Sample Output
//
// [-1, 11] // the numbers could be in reverse order

// # Optimal Space & Time Complexity
//
// O(n) time | O(n) space - where n is the length of the input array

fn main() {
    let array = [3, 5, -4, 8, 11, 1, -1, 6];
    let target_sum = 10;
    println!("{array:?} -> {:?}", two_number_sum(&array, target_sum));
}

fn two_number_sum(array: &[i64], target_sum: i64) -> Vec<i64> {
    todo!()
}

#[cfg(test)]
mod tests;
