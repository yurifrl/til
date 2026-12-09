//! AlgoMonster — two_sum
//! https://algo.monster/problems/two_sum
//!
//! run:  cargo run --bin algomonster_two_sum
//! test: cargo test --bin algomonster_two_sum

// # Two Sum
//
// # Hash Map
// ## Two Sum
// Given an array of integers, return indices of the two numbers such that they add up to a specific target.
//
// You may assume that each input would have exactly one solution, and you may not use the same element twice.
//
// Input: `[7, 2, 11, 15], 9`
//
// Output: `0 1`
//
// ### Try it yourself

// # Examples
//
// Example 1: arr = 2,7,11,15, target = 9
// Example 2: arr = 3,2,4, target = 6
// Same Number: arr = 3,3, target = 6
// stdin sample:
//   11 3 5 2 8 15
//   5

// # Starter code (the build target; body left as AlgoMonster ships it)
//
use std::error;
use std::fmt::Display;
use std::io;
use std::str::FromStr;

fn two_sum(arr: Vec<i32>, target: i32) -> Vec<i32> {
    // WRITE YOUR BRILLIANT CODE HERE
    Vec::new()
}

fn print_words<T: Display>(v: &Vec<T>) {
    let mut iter = v.iter();
    if let Some(val) = iter.next() {
        print!("{}", val);
        for val in iter {
            print!(" {}", val);
        }
    }
    println!();
}

fn main() -> Result<(), Box<dyn error::Error>> {
    let mut line = String::new();
    io::stdin().read_line(&mut line)?;
    let arr = line
        .split_whitespace()
        .map(i32::from_str)
        .collect::<Result<_, _>>()?;
    let mut line = String::new();
    io::stdin().read_line(&mut line)?;
    let target = line.trim_end().parse()?;
    let res = two_sum(arr, target);
    print_words(&res);
    Ok(())
}

#[cfg(test)]
mod tests;
