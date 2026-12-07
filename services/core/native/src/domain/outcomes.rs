//! Outcomes of all-ins of classes of starting hands, run out at random, and what dead cards change.

use std::num::{NonZeroU32, NonZeroUsize};

use crate::domain::cards::Class;
use crate::domain::hand::{Hand, Strength};

/// Number of cards in the deck.
const DECK: u8 = 52;
/// Number of the last card: a card of the grid counts down from it.
const TOP: usize = 51;
/// Number of cards of a board.
const BOARD: usize = 5;
/// Odd number that spreads the seeds of the rows of the tables apart.
const SPREAD: u64 = 0xD1B5_4A32_D192_ED03;

/// Orders of the three hands, the best first.
pub const ORDERS: [[usize; 3]; 6] = [
    [0, 1, 2],
    [0, 2, 1],
    [1, 0, 2],
    [1, 2, 0],
    [2, 0, 1],
    [2, 1, 0],
];

/// Per order: its weight, two hands tied for best, two tied for last, all three tied.
pub type Weights = [[f64; 6]; 4];

/// Two hole cards of a player, as numbers of the deck.
type Hole = [u8; 2];

/// Source of random numbers that steps to its next state.
pub trait Random: Copy {
    /// Returns a random number and the source after it.
    fn step(self) -> (u64, Self);
}

/// Xorshift generator of 64 bits, from a seed other than zero.
#[derive(Clone, Copy)]
pub struct Xorshift {
    /// State of the generator.
    state: u64,
}

impl Xorshift {
    /// Creates the generator of a seed.
    #[must_use]
    pub const fn new(seed: u64) -> Self {
        Self { state: seed }
    }
}

impl Random for Xorshift {
    fn step(self) -> (u64, Self) {
        let shifted = self.state ^ (self.state << 13);
        let shifted = shifted ^ (shifted >> 7);
        let state = shifted ^ (shifted << 17);
        (state, Self { state })
    }
}

/// Three classes of starting hands all-in against each other.
pub struct Triple {
    /// Classes of the three hands, by their index on the grid.
    classes: [usize; 3],
}

impl Triple {
    /// Creates the all-in of three classes.
    #[must_use]
    pub const fn new(classes: [usize; 3]) -> Self {
        Self { classes }
    }
}

/// Outcomes of an all-in over boards dealt at random.
pub trait Runs {
    /// Returns the weights of the outcomes over the samples, and the source after them.
    fn weights<R: Random>(&self, samples: NonZeroU32, random: R) -> (Weights, R);
}

impl Runs for Triple {
    fn weights<R: Random>(&self, samples: NonZeroU32, random: R) -> (Weights, R) {
        let deals = self.deals();
        if deals.is_empty() {
            return ([[0.0; 6]; 4], random);
        }
        let pool = Pool { deals: &deals };
        let add = |totals: Weights, more: Weights| -> Weights {
            std::array::from_fn(|row| std::array::from_fn(|at| totals[row][at] + more[row][at]))
        };
        let (totals, random) =
            (0..samples.get()).fold(([[0.0; 6]; 4], random), |(totals, random), _| {
                let (deal, board, random) = pool.dealt(random);
                let values = deal.map(|hole| Holding { hole }.on(board));
                (add(totals, Strengths { values }.tally()), random)
            });
        let count = f64::from(u32::try_from(deals.len()).unwrap_or(0));
        let scale = count / f64::from(samples.get());
        (totals.map(|row| row.map(|weight| weight * scale)), random)
    }
}

impl Triple {
    /// Returns every deal of the three classes whose hands share no card.
    fn deals(&self) -> Vec<[Hole; 3]> {
        let apart = |deal: &[Hole; 3]| {
            let [one, two, three] =
                deal.map(|hole| hole.iter().map(|&card| 1_u64 << card).sum::<u64>());
            one & two == 0 && one & three == 0 && two & three == 0
        };
        let [first, second, third] = self.classes.map(|class| Holes { class }.cards());
        let (second, third) = (&second, &third);
        first
            .iter()
            .flat_map(|one| {
                second
                    .iter()
                    .flat_map(move |two| third.iter().map(move |three| [*one, *two, *three]))
            })
            .filter(apart)
            .collect()
    }
}

/// Hole cards of every combo of a class.
struct Holes {
    /// Class of the combos, by its index on the grid.
    class: usize,
}

impl Holes {
    /// Returns the two cards of every combo of the class, as numbers of the deck.
    fn cards(&self) -> Vec<Hole> {
        let number = |card: usize| u8::try_from(TOP - card).unwrap_or(0);
        Class::new(self.class)
            .cards()
            .iter()
            .map(|pair| pair.map(number))
            .collect()
    }
}

/// Deals of an all-in, run out over boards drawn at random.
struct Pool<'deals, const PLAYERS: usize> {
    /// Deals whose hands share no card.
    deals: &'deals [[Hole; PLAYERS]],
}

impl<const PLAYERS: usize> Pool<'_, PLAYERS> {
    /// Returns a deal drawn at random, a board drawn from the deck it leaves, and the source.
    fn dealt<R: Random>(&self, random: R) -> ([Hole; PLAYERS], [u8; BOARD], R) {
        let (pick, random) = random.step();
        let deal = self.deals[Pick(pick).among(self.deals.len())];
        let (board, random) = Board {
            used: deal.as_flattened(),
        }
        .drawn(random);
        (deal, board, random)
    }
}

/// Hole cards of a player at the showdown.
struct Holding {
    /// Two cards of the player.
    hole: Hole,
}

impl Holding {
    /// Returns the strength of the hand over a board: a higher one wins.
    fn on(&self, board: [u8; BOARD]) -> u32 {
        let [first, second] = self.hole;
        Hand::new([
            first, second, board[0], board[1], board[2], board[3], board[4],
        ])
        .strength()
    }
}

/// Board of an all-in, drawn from the deck its deal leaves.
struct Board<'cards> {
    /// Hole cards of the players, out of the deck.
    used: &'cards [u8],
}

impl Board<'_> {
    /// Returns five cards drawn from the deck left by the deal.
    fn drawn<R: Random>(&self, random: R) -> ([u8; BOARD], R) {
        let deck: Vec<u8> = (0..DECK).filter(|card| !self.used.contains(card)).collect();
        let (_, board, random) = (0..BOARD).fold(
            (deck, [0; BOARD], random),
            |(mut deck, mut board, random), at| {
                let (pick, random) = random.step();
                board[at] = deck.remove(Pick(pick).among(deck.len()));
                (deck, board, random)
            },
        );
        (board, random)
    }
}

/// Random number that picks one of a count of choices.
struct Pick(u64);

impl Pick {
    /// Returns the place of the choice it picks among a count of them.
    fn among(&self, count: usize) -> usize {
        usize::try_from(self.0 % u64::try_from(count).unwrap_or(1)).unwrap_or(0)
    }
}

/// Seed of a table that every row of it spreads apart.
struct Seed(u64);

impl Seed {
    /// Returns the source of random numbers of the row of a class.
    fn row(&self, first: usize) -> Xorshift {
        let offset = u64::try_from(first).unwrap_or(0) + 1;
        Xorshift::new(self.0 ^ offset.wrapping_mul(SPREAD))
    }
}

/// Rows of a table, one per class, built apart on a number of threads.
struct Rows {
    /// Number of rows.
    size: usize,
    /// Threads that build them.
    threads: NonZeroUsize,
}

impl Rows {
    /// Returns the entries of every row, built on the threads.
    fn entries<T: Send>(&self, row: impl Fn(usize) -> Vec<T> + Sync) -> Vec<T> {
        let firsts: Vec<usize> = (0..self.size).collect();
        let chunk = firsts.len().div_ceil(self.threads.get()).max(1);
        let (sender, receiver) = std::sync::mpsc::channel::<Vec<T>>();
        let row = &row;
        std::thread::scope(|scope| {
            for rows in firsts.chunks(chunk) {
                let sender = sender.clone();
                scope.spawn(move || {
                    let entries = rows.iter().flat_map(|&first| row(first)).collect();
                    let _ = sender.send(entries);
                });
            }
        });
        drop(sender);
        receiver.iter().flatten().collect()
    }
}

/// Outcome tables of every three classes of the first ones of the grid.
pub struct Tables {
    /// Number of classes, from the first of the grid.
    size: usize,
    /// Run-outs of every all-in of the classes.
    samples: NonZeroU32,
    /// Seed of the run-outs.
    seed: u64,
    /// Threads that build the tables.
    threads: NonZeroUsize,
}

impl Tables {
    /// Creates the tables of a number of classes, run out from a seed.
    #[must_use]
    pub const fn new(size: usize, samples: NonZeroU32, seed: u64, threads: NonZeroUsize) -> Self {
        Self {
            size,
            samples,
            seed,
            threads,
        }
    }
}

/// Tables of classes laid out with the first class slowest, in two halves.
pub trait Tabulated {
    /// Returns the orders or the equity shifts, then the ties.
    fn tables(&self) -> (Vec<f64>, Vec<f64>);
}

impl Tabulated for Tables {
    fn tables(&self) -> (Vec<f64>, Vec<f64>) {
        let cells = self.size.pow(3);
        let rows = Rows {
            size: self.size,
            threads: self.threads,
        };
        let entries = rows.entries(|first| self.row(first));
        let mut blocks = vec![vec![0.0; cells]; 4];
        for (cell, weights) in entries {
            for (block, weight) in blocks.iter_mut().zip(weights) {
                block[cell] = weight;
            }
        }
        let orders = blocks.remove(0);
        (orders, blocks.concat())
    }
}

/// Cell of the tables and its order and ties.
type Entry = (usize, [f64; 4]);

impl Tables {
    /// Returns the cells of every three classes whose first is the one given, run from its seed.
    fn row(&self, first: usize) -> Vec<Entry> {
        let random = Seed(self.seed).row(first);
        let size = self.size;
        let triples = (first..size)
            .flat_map(|second| (second..size).map(move |third| [first, second, third]));
        let (entries, _) = triples.fold((Vec::new(), random), |(entries, random), classes| {
            let (weights, random) = Triple::new(classes).weights(self.samples, random);
            ([entries, self.cells(classes, &weights)].concat(), random)
        });
        entries
    }

    /// Returns the cells of the orders of three classes, averaged where repeated classes meet.
    fn cells(&self, classes: [usize; 3], weights: &Weights) -> Vec<Entry> {
        let size = self.size;
        let cells = ORDERS.map(|order| {
            let [first, second, third] = order.map(|seat| classes[seat]);
            (first * size + second) * size + third
        });
        let mean = |cell: usize, row: usize| {
            let matching: Vec<f64> = (0..ORDERS.len())
                .filter(|&at| cells[at] == cell)
                .map(|at| weights[row][at])
                .collect();
            matching.iter().sum::<f64>() / f64::from(u32::try_from(matching.len()).unwrap_or(1))
        };
        cells
            .iter()
            .enumerate()
            .filter(|(at, cell)| !cells[..*at].contains(cell))
            .map(|(_, &cell)| (cell, std::array::from_fn(|row| mean(cell, row))))
            .collect()
    }
}

/// Strengths of the three hands at the showdown.
struct Strengths {
    /// Strength of every hand: a higher one wins.
    values: [u32; 3],
}

impl Strengths {
    /// Returns the outcome of one showdown as weights.
    fn tally(&self) -> Weights {
        let ordered = ORDERS.map(|order| order.map(|seat| self.values[seat]));
        let fits = ordered.map(|[best, middle, worst]| best >= middle && middle >= worst);
        let count = fits.iter().filter(|fit| **fit).count();
        let share = 1.0 / f64::from(u32::try_from(count).unwrap_or(1));
        let [first, second, third] = self.values;
        let all = f64::from(u8::from(first == second && second == third));
        [
            fits.map(|fit| if fit { share } else { 0.0 }),
            ordered
                .map(|[best, middle, worst]| f64::from(u8::from(best == middle && middle > worst))),
            ordered
                .map(|[best, middle, worst]| f64::from(u8::from(best > middle && middle == worst))),
            [all; 6],
        ]
    }
}

/// Number of ranks of cards.
const RANKS: usize = 13;
/// Number of suits: cards of every rank in the deck.
const SUITS: usize = 4;

/// Per rank, what one dead card of it changes in the equity of the first hand and in the ties.
pub type Shifts = [[f64; RANKS]; 2];

/// Two classes of starting hands all-in against each other.
pub struct Matchup {
    /// Classes of the two hands, by their index on the grid.
    classes: [usize; 2],
}

impl Matchup {
    /// Creates the all-in of two classes.
    #[must_use]
    pub const fn new(classes: [usize; 2]) -> Self {
        Self { classes }
    }
}

/// What the cards of players who folded change in an all-in, over boards dealt at random.
pub trait Dead {
    /// Returns the shifts of every rank over the samples, and the source after them.
    fn shifts<R: Random>(&self, samples: NonZeroU32, random: R) -> (Shifts, R);
}

impl Dead for Matchup {
    fn shifts<R: Random>(&self, samples: NonZeroU32, random: R) -> (Shifts, R) {
        let deals = self.deals();
        let pool = Pool { deals: &deals };
        let (sums, random) = (0..samples.get()).fold((Sums::EMPTY, random), |(sums, random), _| {
            let (deal, board, random) = pool.dealt(random);
            (sums.plus(&Runout { deal, board }), random)
        });
        let [equity, ties] = sums.shifts();
        let same = self.classes[0] == self.classes[1];
        ([if same { [0.0; RANKS] } else { equity }, ties], random)
    }
}

impl Matchup {
    /// Returns every deal of the two classes whose hands share no card.
    fn deals(&self) -> Vec<[Hole; 2]> {
        let [first, second] = self.classes.map(|class| Holes { class }.cards());
        let second = &second;
        first
            .iter()
            .flat_map(|one| second.iter().map(move |two| [*one, *two]))
            .filter(|[one, two]| !one.iter().any(|card| two.contains(card)))
            .collect()
    }
}

/// One run-out of a heads-up all-in.
struct Runout {
    /// Hole cards of the two players.
    deal: [Hole; 2],
    /// Board dealt to them.
    board: [u8; BOARD],
}

impl Runout {
    /// Returns the equity of the first hand, a tie counted as half a win, and whether they tie.
    fn results(&self) -> [f64; 2] {
        let [first, second] = self.deal.map(|hole| Holding { hole }.on(self.board));
        let tie = f64::from(u8::from(first == second));
        [f64::from(u8::from(first > second)) + tie / 2.0, tie]
    }

    /// Returns a weight of every rank whose mean over the boards is zero.
    fn weights(&self) -> [f64; RANKS] {
        let held = self.deal.as_flattened();
        let count = |cards: &[u8], rank: usize| {
            cards
                .iter()
                .filter(|&&card| (TOP - usize::from(card)) / SUITS == rank)
                .count()
        };
        let number = |count: usize| f64::from(u32::try_from(count).unwrap_or(0));
        let deck = number(usize::from(DECK) - held.len());
        let unseen = deck - number(BOARD);
        std::array::from_fn(|rank| {
            let left = number(SUITS - count(held, rank));
            let drawn = number(count(&self.board, rank));
            number(BOARD).mul_add(left, -deck * drawn) / unseen / number(SUITS)
        })
    }
}

/// Sums over the run-outs of an all-in that tell what dead cards of every rank change.
struct Sums {
    /// Number of run-outs.
    count: f64,
    /// Sums of the equity and of the ties.
    results: [f64; 2],
    /// Sums of the equity and of the ties, each times the weight of every rank.
    weighted: Shifts,
    /// Sums of the weights of every rank.
    weights: [f64; RANKS],
}

impl Sums {
    /// Sums of no run-out.
    const EMPTY: Self = Self {
        count: 0.0,
        results: [0.0; 2],
        weighted: [[0.0; RANKS]; 2],
        weights: [0.0; RANKS],
    };

    /// Returns the sums with one more run-out.
    fn plus(&self, runout: &Runout) -> Self {
        let results = runout.results();
        let weights = runout.weights();
        Self {
            count: self.count + 1.0,
            results: std::array::from_fn(|at| self.results[at] + results[at]),
            weighted: std::array::from_fn(|at| {
                std::array::from_fn(|rank| {
                    results[at].mul_add(weights[rank], self.weighted[at][rank])
                })
            }),
            weights: std::array::from_fn(|rank| self.weights[rank] + weights[rank]),
        }
    }

    /// Returns what one dead card of every rank changes, centred on the mean results.
    fn shifts(&self) -> Shifts {
        std::array::from_fn(|at| {
            std::array::from_fn(|rank| {
                let mean = self.results[at] / self.count;
                (-mean).mul_add(self.weights[rank], self.weighted[at][rank]) / self.count
            })
        })
    }
}

/// What dead cards change in the heads-up all-ins of every two classes of outcome tables.
pub struct DeadTables {
    /// Classes, run-outs of every two of them, seed and threads of the outcome tables.
    outcomes: Tables,
}

impl DeadTables {
    /// Creates the tables of the classes of outcome tables, run out the same way.
    #[must_use]
    pub const fn new(outcomes: Tables) -> Self {
        Self { outcomes }
    }
}

impl Tabulated for DeadTables {
    fn tables(&self) -> (Vec<f64>, Vec<f64>) {
        let size = self.outcomes.size;
        let cells = size * size * RANKS;
        let rows = Rows {
            size,
            threads: self.outcomes.threads,
        };
        let entries = rows.entries(|first| self.row(first));
        let (mut equity, mut ties) = (vec![0.0; cells], vec![0.0; cells]);
        for (cell, [shift, tie]) in entries {
            equity[cell] = shift;
            ties[cell] = tie;
        }
        (equity, ties)
    }
}

impl DeadTables {
    /// Returns the cells of every two classes whose first is the one given, both ways round.
    fn row(&self, first: usize) -> Vec<(usize, [f64; 2])> {
        let size = self.outcomes.size;
        let (entries, _) = (first..size).fold(
            (Vec::new(), Seed(self.outcomes.seed).row(first)),
            |(entries, random), second| {
                let ([equity, ties], random) =
                    Matchup::new([first, second]).shifts(self.outcomes.samples, random);
                let cells = (0..RANKS).flat_map(|rank| {
                    [
                        (
                            (first * size + second) * RANKS + rank,
                            [equity[rank], ties[rank]],
                        ),
                        (
                            (second * size + first) * RANKS + rank,
                            [-equity[rank], ties[rank]],
                        ),
                    ]
                });
                ([entries, cells.collect()].concat(), random)
            },
        );
        entries
    }
}

#[cfg(test)]
mod tests {
    use std::num::NonZeroU32;

    use std::num::NonZeroUsize;

    use super::{
        Dead, DeadTables, Matchup, ORDERS, Random, Runout, Runs, Shifts, Strengths, Sums, Tables,
        Tabulated, Triple, Weights, Xorshift,
    };
    use crate::domain::cards::{Classes, Grid};

    /// Source that gives zero every time.
    #[derive(Clone, Copy)]
    struct Zeros;

    impl Random for Zeros {
        fn step(self) -> (u64, Self) {
            (0, self)
        }
    }

    fn class(label: &str) -> usize {
        Grid.class(label).unwrap_or(0)
    }

    fn samples(count: u32) -> NonZeroU32 {
        NonZeroU32::new(count).unwrap_or(NonZeroU32::MIN)
    }

    fn tally(values: [u32; 3]) -> Weights {
        Strengths { values }.tally()
    }

    #[test]
    fn xorshift_steps_from_its_seed() {
        let (first, next) = Xorshift::new(1).step();
        assert_eq!(first, 1_082_269_761);
        assert_eq!(next.step().0, 1_152_992_998_833_853_505);
    }

    #[test]
    fn strict_order_weighs_one_for_its_order_only() {
        assert_eq!(tally([3, 2, 1])[0], [1.0, 0.0, 0.0, 0.0, 0.0, 0.0]);
        assert_eq!(tally([1, 2, 3])[0], [0.0, 0.0, 0.0, 0.0, 0.0, 1.0]);
        assert_eq!(tally([3, 2, 1])[1..], [[0.0; 6]; 3]);
    }

    #[test]
    fn tie_for_best_is_split_and_counted() {
        let weights = tally([3, 3, 1]);
        assert_eq!(weights[0], [0.5, 0.0, 0.5, 0.0, 0.0, 0.0]);
        assert_eq!(weights[1], [1.0, 0.0, 1.0, 0.0, 0.0, 0.0]);
        assert_eq!(weights[2..], [[0.0; 6]; 2]);
    }

    #[test]
    fn tie_for_last_is_split_and_counted() {
        let weights = tally([3, 1, 1]);
        assert_eq!(weights[0], [0.5, 0.5, 0.0, 0.0, 0.0, 0.0]);
        assert_eq!(weights[2], [1.0, 1.0, 0.0, 0.0, 0.0, 0.0]);
        assert_eq!(weights[1], [0.0; 6]);
        assert_eq!(weights[3], [0.0; 6]);
    }

    #[test]
    fn tie_of_all_three_fits_every_order() {
        let sixth = 1.0 / 6.0;
        let weights = tally([2, 2, 2]);
        assert_eq!(weights[0], [sixth; 6]);
        assert_eq!(weights[3], [1.0; 6]);
        assert_eq!(weights[1..3], [[0.0; 6]; 2]);
    }

    #[test]
    fn classes_that_cannot_be_dealt_together_weigh_nothing() {
        let aces = class("AA");
        let (weights, _) = Triple::new([aces; 3]).weights(samples(10), Xorshift::new(7));
        assert_eq!(weights, [[0.0; 6]; 4]);
    }

    #[test]
    fn orders_sum_to_the_combo_triples_apart() {
        let classes = [class("AA"), class("KK"), class("QQ")];
        let (weights, _) = Triple::new(classes).weights(samples(50), Xorshift::new(7));
        assert!((weights[0].iter().sum::<f64>() - 216.0).abs() < 1e-9);
    }

    #[test]
    fn board_of_the_lowest_cards_ties_three_aces_with_kings() {
        let classes = [class("AKo"); 3];
        let (weights, _) = Triple::new(classes).weights(samples(1), Zeros);
        assert_eq!(weights[3], [264.0; 6]);
        assert!(weights[0].iter().all(|weight| (weight - 44.0).abs() < 1e-9));
    }

    #[test]
    fn run_outs_follow_the_seed() {
        let classes = [class("AKs"), class("QQ"), class("72o")];
        let triple = Triple::new(classes);
        let (first, _) = triple.weights(samples(200), Xorshift::new(11));
        let (again, _) = triple.weights(samples(200), Xorshift::new(11));
        let (other, _) = triple.weights(samples(200), Xorshift::new(12));
        assert_eq!(first, again);
        assert_ne!(first, other);
    }

    fn threads(count: usize) -> NonZeroUsize {
        NonZeroUsize::new(count).unwrap_or(NonZeroUsize::MIN)
    }

    #[test]
    fn tables_lay_out_every_three_classes_of_the_size() {
        let (orders, ties) = Tables::new(2, samples(20), 5, threads(1)).tables();
        assert_eq!((orders.len(), ties.len()), (8, 24));
    }

    #[test]
    fn tables_of_repeated_classes_sum_to_their_combo_triples() {
        let (orders, ties) = Tables::new(2, samples(20), 5, threads(1)).tables();
        let cell = |order: [usize; 3]| {
            let [first, second, third] = order.map(|seat| [1, 1, 0][seat]);
            (first * 2 + second) * 2 + third
        };
        let total: f64 = ORDERS.iter().map(|order| orders[cell(*order)]).sum();
        assert!((total - 12.0).abs() < 1e-9);
        assert_eq!(&orders[..3], [0.0; 3]);
        assert!(ties[16..].iter().any(|all| *all > 0.0));
    }

    #[test]
    fn tables_do_not_depend_on_the_threads() {
        let one = Tables::new(3, samples(30), 9, threads(1)).tables();
        let three = Tables::new(3, samples(30), 9, threads(3)).tables();
        let other = Tables::new(3, samples(30), 10, threads(3)).tables();
        assert_eq!(one, three);
        assert_ne!(one, other);
    }

    #[test]
    fn outcomes_match_the_tables_of_the_old_trainer() {
        let golden: [([&str; 3], usize, f64, f64); 4] = [
            (["AA", "KK", "QQ"], 0, 138.456, 216.0),
            (["AKs", "QQ", "72o"], 0, 119.472, 288.0),
            (["22", "AKo", "JTs"], 0, 68.352, 288.0),
            (["AKo", "AKo", "QQ"], 1, 154.728, 504.0),
        ];
        for (labels, row, old, triples) in golden {
            let (weights, _) =
                Triple::new(labels.map(class)).weights(samples(20_000), Xorshift::new(3));
            let share = old / triples;
            let error = (share * (1.0 - share) / 1000.0).sqrt() * triples;
            let ours = weights[row][0];
            assert!((ours - old).abs() < 3.0 * error, "{labels:?}: {ours}");
        }
    }

    #[test]
    fn tables_of_distinct_classes_sum_to_their_combo_triples() {
        let (orders, _) = Tables::new(3, samples(20), 5, threads(2)).tables();
        let cell = |order: [usize; 3]| {
            let [first, second, third] = order;
            (first * 3 + second) * 3 + third
        };
        let total: f64 = ORDERS.iter().map(|order| orders[cell(*order)]).sum();
        assert!((total - 12.0).abs() < 1e-9);
    }

    fn shifts(labels: [&str; 2], seed: u64) -> Shifts {
        Matchup::new(labels.map(class))
            .shifts(samples(20_000), Xorshift::new(seed))
            .0
    }

    #[test]
    fn dead_kings_raise_the_equity_of_aces_against_kings() {
        let [equity, _] = shifts(["AA", "KK"], 3);
        assert!(equity[1] > 0.02, "{equity:?}");
    }

    #[test]
    fn shifts_of_two_classes_sum_to_zero_over_the_ranks() {
        let [equity, ties] = shifts(["AKs", "QQ"], 3);
        assert!(equity.iter().sum::<f64>().abs() < 1e-9);
        assert!(ties.iter().sum::<f64>().abs() < 1e-9);
        assert!(equity.iter().any(|shift| shift.abs() > 0.01));
    }

    #[test]
    fn a_class_against_itself_gains_no_equity_from_dead_cards() {
        let [equity, ties] = shifts(["AKo", "AKo"], 3);
        assert_eq!(equity, [0.0; 13]);
        assert!(ties.iter().any(|shift| shift.abs() > 1e-4), "{ties:?}");
    }

    #[test]
    fn dead_cards_follow_the_seed() {
        let first = shifts(["AKs", "72o"], 11);
        assert_eq!(first, shifts(["AKs", "72o"], 11));
        assert_ne!(first, shifts(["AKs", "72o"], 12));
    }

    #[test]
    fn dead_cards_match_the_table_of_the_old_trainer() {
        let golden: [([&str; 2], usize, usize, f64); 4] = [
            (["AA", "KK"], 0, 1, 0.0366),
            (["AKs", "QQ"], 0, 0, -0.0315),
            (["AKs", "QQ"], 0, 2, 0.0211),
            (["72o", "AKo"], 0, 7, -0.0294),
        ];
        for (labels, row, rank, old) in golden {
            let ours = shifts(labels, 3)[row][rank];
            assert!((ours - old).abs() < 0.004, "{labels:?} {rank}: {ours}");
        }
    }

    const ROYAL: [u8; 5] = [51, 47, 43, 39, 35];

    fn runout(deal: [[u8; 2]; 2], board: [u8; 5]) -> Runout {
        Runout { deal, board }
    }

    #[test]
    fn runout_scores_a_win_a_loss_and_a_tie() {
        let board = [44, 40, 36, 30, 26];
        assert_eq!(runout([[51, 50], [0, 5]], board).results(), [1.0, 0.0]);
        assert_eq!(runout([[0, 5], [51, 50]], board).results(), [0.0, 0.0]);
        assert_eq!(runout([[0, 4], [1, 5]], ROYAL).results(), [0.5, 1.0]);
    }

    #[test]
    fn runout_weighs_ranks_by_the_cards_left_and_drawn() {
        let weights = runout([[0, 4], [1, 5]], ROYAL).weights();
        let expected = |left: f64, drawn: f64| 5.0f64.mul_add(left, -48.0 * drawn) / 43.0 / 4.0;
        assert!((weights[0] - expected(4.0, 1.0)).abs() < 1e-15);
        assert!((weights[5] - expected(4.0, 0.0)).abs() < 1e-15);
        assert!((weights[12] - expected(2.0, 0.0)).abs() < 1e-15);
    }

    #[test]
    fn one_runout_shifts_nothing() {
        let tie = runout([[0, 4], [1, 5]], ROYAL);
        let shifts = Sums::EMPTY.plus(&tie).shifts();
        assert!(
            shifts
                .as_flattened()
                .iter()
                .all(|shift| shift.abs() < 1e-15)
        );
    }

    fn dead(size: usize, runs: NonZeroU32, seed: u64, count: NonZeroUsize) -> (Vec<f64>, Vec<f64>) {
        DeadTables::new(Tables::new(size, runs, seed, count)).tables()
    }

    #[test]
    fn dead_tables_mirror_every_two_classes() {
        let (equity, ties) = dead(3, samples(50), 5, threads(2));
        assert_eq!((equity.len(), ties.len()), (117, 117));
        let cell = |first: usize, second: usize, rank: usize| (first * 3 + second) * 13 + rank;
        assert!((0..13).all(|rank| {
            equity[cell(0, 2, rank)].to_bits() == (-equity[cell(2, 0, rank)]).to_bits()
                && ties[cell(0, 2, rank)].to_bits() == ties[cell(2, 0, rank)].to_bits()
        }));
        assert!(equity.iter().any(|shift| shift.abs() > 0.0));
        assert!(ties.iter().any(|shift| shift.abs() > 0.0));
    }

    #[test]
    fn dead_tables_do_not_depend_on_the_threads() {
        let one = dead(3, samples(30), 9, threads(1));
        let three = dead(3, samples(30), 9, threads(3));
        let other = dead(3, samples(30), 10, threads(3));
        assert_eq!(one, three);
        assert_ne!(one, other);
    }

    #[test]
    fn tables_are_run_from_the_seed_of_every_row() {
        let (orders, ties) = Tables::new(2, samples(20), 5, threads(1)).tables();
        assert_eq!((orders[3], ties[11]), (4.8, 9.6));
    }
}
