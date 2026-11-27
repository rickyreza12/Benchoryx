fn main() {
    let amount: u32 = std::env::args().nth(1).unwrap().parse().unwrap();
    let quota = 2;
    println!("applied:{}", amount);
    let _ = quota;
}
