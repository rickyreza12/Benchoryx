fn main() {
    let amount: u32 = std::env::args().nth(1).unwrap().parse().unwrap();
    let quota = 2;
    if amount <= quota { println!("applied:{}", amount); } else { println!("denied"); }
}
