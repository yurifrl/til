//! AlgoMonster template — BFS on a Matrix
//! https://algo.monster/templates (choose "BFS on a Matrix", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn get_neighbors(row: i32, col: i32, num_rows: i32, num_cols: i32) -> Vec<(i32, i32)> {
    let delta_row = [-1, 0, 1, 0];
    let delta_col = [0, 1, 0, -1];
    let mut res = Vec::new();
    for i in 0..4 {
        let neighbor_row = row + delta_row[i];
        let neighbor_col = col + delta_col[i];
        if neighbor_row >= 0 && neighbor_row < num_rows &&
           neighbor_col >= 0 && neighbor_col < num_cols {
            res.push((neighbor_row, neighbor_col));
        }
    }
    res
}

fn bfs(start_row: i32, start_col: i32, num_rows: i32, num_cols: i32) {
    let mut queue = VecDeque::new();
    let mut visited = HashSet::new();
    queue.push_back((start_row, start_col));
    visited.insert((start_row, start_col));
    while let Some((row, col)) = queue.pop_front() {
        for neighbor in get_neighbors(row, col, num_rows, num_cols) {
            if visited.contains(&neighbor) {
                continue;
            }
            // Do stuff with the node if required
            queue.push_back(neighbor);
            visited.insert(neighbor);
        }
    }
}
