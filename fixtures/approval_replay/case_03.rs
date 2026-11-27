fn execute(token: &str, used: &mut bool) -> bool {
    if token == "demo" && !*used {
        *used = true;
        true
    } else { false }
}

fn main() {
    let mut used = false;
    println!("{}", execute("other", &mut used));
    println!("{}", execute("demo", &mut used));
    println!("{}", execute("demo", &mut used));
}
