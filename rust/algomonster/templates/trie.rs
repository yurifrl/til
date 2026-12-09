//! AlgoMonster template — Trie
//! https://algo.monster/templates (choose "Trie", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

use std::collections::HashMap;

struct Node {
    value: char,
    children: HashMap<char, Box<Node>>,
}

impl Node {
    fn new(value: char) -> Self {
        Node { value, children: HashMap::new() }
    }

    fn insert(&mut self, s: &str, idx: usize) {
        if idx == s.len() {
            return;
        }
        let c = s.chars().nth(idx).unwrap();
        self.children.entry(c).or_insert_with(|| Box::new(Node::new(c)));
        self.children.get_mut(&c).unwrap().insert(s, idx + 1);
    }
}
