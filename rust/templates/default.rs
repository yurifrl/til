//! {{path}}

fn main() {
    println!("{}", solve(""));
}

fn solve(input: &str) -> usize {
    input.len()
}

#[cfg(test)]
#[path = "{{name}}_test.rs"]
mod tests;
