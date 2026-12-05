fn main() {
    println!("{}", solve(""));
}

fn solve(input: &str) -> usize {
    input.len()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn sample() {
        assert_eq!(solve("abc"), 3);
    }
}
