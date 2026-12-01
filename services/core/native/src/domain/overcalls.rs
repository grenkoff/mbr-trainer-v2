//! Push/fold at a final table with overcalls: up to three players all-in, solved by fictitious play.

use crate::domain::board::{Showdown, Step};
use crate::domain::cards::CLASSES;
use crate::domain::game::{Decision, Equilibrium, Spot};
use crate::domain::outcomes::ORDERS;
use crate::domain::square::{Matrix, Square};
use crate::domain::table::Outcomes;

/// Rounds of fictitious play with the overcalls in.
const ROUNDS: usize = 40;
/// Weight of the later rounds, as without overcalls.
const AVERAGING: f64 = 4.0;
/// Rounds the solution without overcalls counts for in the average.
const HEAD_START: f64 = 1.0;
/// Hands played less often than this in the solution without overcalls start folded.
const STARTING: f64 = 0.02;
/// Hands played less often than this are left out of the all-ins of three.
const RARE: f64 = 0.03;
/// Smallest weight that still counts.
const SMALLEST: f64 = 1e-12;
/// Smallest weight of the hands of three players that still counts.
const EMPTY: f64 = 1e-9;
/// Number of strict orders of three hands.
const STRICT: usize = 6;
/// Number of entries of the tables: the strict orders, then the ties.
const ENTRIES: usize = 13;
/// Block of the tables and the roles of the hands along its axes, for every entry.
const LAYOUT: [(usize, [usize; 3]); ENTRIES] = [
    (0, [0, 1, 2]),
    (0, [0, 2, 1]),
    (0, [1, 0, 2]),
    (0, [1, 2, 0]),
    (0, [2, 0, 1]),
    (0, [2, 1, 0]),
    (1, [0, 1, 2]),
    (1, [0, 2, 1]),
    (1, [1, 2, 0]),
    (2, [0, 1, 2]),
    (2, [1, 0, 2]),
    (2, [2, 0, 1]),
    (3, [0, 1, 2]),
];
/// Groups of tied roles, the best first, of every tie after the strict orders.
const TIES: [&[&[usize]]; ENTRIES - STRICT] = [
    &[&[0, 1], &[2]],
    &[&[0, 2], &[1]],
    &[&[1, 2], &[0]],
    &[&[0], &[1, 2]],
    &[&[1], &[0, 2]],
    &[&[2], &[0, 1]],
    &[&[0, 1, 2]],
];

/// Outcome tables of 3-way all-ins.
pub trait Triples: Sync {
    /// Returns the weight of an entry for the hands of the shover, the caller and the overcaller.
    fn weight(&self, entry: usize, hands: [usize; 3]) -> f64;
    /// Returns, for every two hands of the shover and the caller, every entry over the overcallers.
    fn against(&self, over: &[f64]) -> Vec<[f64; ENTRIES]>;
    /// Returns, for every hand of the overcaller, every entry over the shovers and the callers.
    fn behind(&self, matrix: &[f64]) -> Vec<[f64; ENTRIES]>;
}

/// Outcome tables read from their numbers: the orders, the ties for best, for last and of all three.
pub struct ThreeWay {
    /// Every block of the tables, the first class slowest.
    blocks: [Vec<f32>; 4],
}

impl ThreeWay {
    /// Creates the tables from their blocks.
    #[must_use]
    pub const fn new(blocks: [Vec<f32>; 4]) -> Self {
        Self { blocks }
    }

    /// Returns the block of an entry and how far the hand of every role moves along it.
    fn strides(&self, entry: usize) -> (&[f32], [usize; 3]) {
        let (block, roles) = LAYOUT[entry];
        let mut strides = [0; 3];
        for (place, &role) in roles.iter().enumerate() {
            strides[role] = CLASSES.pow(u32::try_from(2 - place).unwrap_or(0));
        }
        (&self.blocks[block], strides)
    }
}

impl Triples for ThreeWay {
    fn weight(&self, entry: usize, hands: [usize; 3]) -> f64 {
        let (block, strides) = self.strides(entry);
        let at: usize = hands
            .iter()
            .zip(strides)
            .map(|(hand, stride)| hand * stride)
            .sum();
        f64::from(block[at])
    }

    fn against(&self, over: &[f64]) -> Vec<[f64; ENTRIES]> {
        let support = Support { shares: over }.kept();
        Columns {
            cells: CLASSES * CLASSES,
        }
        .built(|entry| self.overcallers(entry, &support))
    }

    fn behind(&self, matrix: &[f64]) -> Vec<[f64; ENTRIES]> {
        let cells = Support { shares: matrix }.kept();
        Columns { cells: CLASSES }.built(|entry| self.reached(entry, &cells))
    }
}

impl ThreeWay {
    /// Returns an entry for every two hands of the shover and the caller, over the overcallers.
    fn overcallers(&self, entry: usize, support: &[(usize, f64)]) -> Vec<f64> {
        let (block, [shover, caller, third]) = self.strides(entry);
        let mut column = vec![0.0; CLASSES * CLASSES];
        for &(hand, share) in support {
            for (row, cells) in column.chunks_mut(CLASSES).enumerate() {
                let base = hand * third + row * shover;
                for (other, cell) in cells.iter_mut().enumerate() {
                    *cell = f64::from(block[base + other * caller]).mul_add(share, *cell);
                }
            }
        }
        column
    }

    /// Returns an entry for every hand of the overcaller, over the shovers and callers that reach him.
    fn reached(&self, entry: usize, cells: &[(usize, f64)]) -> Vec<f64> {
        let (block, [shover, caller, third]) = self.strides(entry);
        let mut column = vec![0.0; CLASSES];
        for &(cell, share) in cells {
            let base = (cell / CLASSES) * shover + (cell % CLASSES) * caller;
            for (hand, weight) in column.iter_mut().enumerate() {
                *weight = f64::from(block[base + hand * third]).mul_add(share, *weight);
            }
        }
        column
    }
}

/// Entries of the tables for a number of cells, built side by side.
struct Columns {
    /// Number of cells of every entry.
    cells: usize,
}

impl Columns {
    /// Returns every entry, each built by its own thread, laid out cell by cell.
    fn built(&self, column: impl Fn(usize) -> Vec<f64> + Sync) -> Vec<[f64; ENTRIES]> {
        let (sender, receiver) = std::sync::mpsc::channel::<(usize, Vec<f64>)>();
        std::thread::scope(|scope| {
            for entry in 0..ENTRIES {
                let sender = sender.clone();
                let column = &column;
                scope.spawn(move || {
                    let _ = sender.send((entry, column(entry)));
                });
            }
        });
        drop(sender);
        let mut sums = vec![[0.0; ENTRIES]; self.cells];
        for (entry, column) in receiver {
            for (sum, weight) in sums.iter_mut().zip(column) {
                sum[entry] = weight;
            }
        }
        sums
    }
}

/// Shares of a range or of a matrix, of which only those above zero count.
struct Support<'shares> {
    /// Share of every class or cell.
    shares: &'shares [f64],
}

impl Support<'_> {
    /// Returns every class or cell with a share above zero, with its share.
    fn kept(&self) -> Vec<(usize, f64)> {
        self.shares
            .iter()
            .enumerate()
            .filter(|(_, share)| **share > 0.0)
            .map(|(at, share)| (at, *share))
            .collect()
    }
}

/// Hand of a final table about to be played as push/fold with overcalls.
pub struct Overcalls<'tables> {
    /// Spot without overcalls, the start of the play.
    spot: Spot,
    /// Outcome tables of 3-way all-ins.
    tables: &'tables dyn Triples,
}

impl<'tables> Overcalls<'tables> {
    /// Creates the spot with overcalls.
    #[must_use]
    pub const fn new(spot: Spot, tables: &'tables dyn Triples) -> Self {
        Self { spot, tables }
    }
}

impl Equilibrium for Overcalls<'_> {
    fn solve(&self) -> Vec<Decision> {
        let field = self.field();
        let (lines, values) = self.settle(&field);
        let keys = (0..field.players - 1)
            .map(|opener| vec![opener])
            .chain(
                field
                    .pairs
                    .iter()
                    .map(|&(opener, caller)| vec![opener, caller]),
            )
            .chain(field.triples.iter().map(|triple| triple.to_vec()));
        let ranges = lines
            .pushes
            .into_iter()
            .chain(lines.calls)
            .chain(lines.overs);
        let answers = values
            .pushes
            .into_iter()
            .chain(values.calls)
            .chain(values.overs);
        keys.zip(ranges.zip(answers))
            .map(|(key, (play, (gain, fold)))| Decision::new(key, play, gain, fold))
            .collect()
    }

    fn start(&self) -> Vec<f64> {
        let field = self.field();
        self.settle(&field).1.start
    }
}

impl Overcalls<'_> {
    /// Returns the field of the table: who may play against whom, and every way the hand ends.
    fn field(&self) -> Field<'_> {
        let table = self.spot.table();
        let players = table.seats();
        let pairs: Vec<(usize, usize)> = (0..players - 1)
            .flat_map(|opener| (opener + 1..players).map(move |caller| (opener, caller)))
            .collect();
        let triples: Vec<[usize; 3]> = pairs
            .iter()
            .filter(|&&(_, caller)| caller + 1 < players)
            .flat_map(|&(opener, caller)| {
                (caller + 1..players).map(move |third| [opener, caller, third])
            })
            .collect();
        let threes = triples
            .iter()
            .map(|triple| Threes::new(*triple).values(table))
            .collect();
        Field {
            players,
            pairs,
            triples,
            deck: Kit {
                deck: self.spot.deck_tables(),
                tables: self.tables,
            }
            .hands(),
            steals: (0..players).map(|taker| table.steal(taker)).collect(),
            showdowns: self.spot.showdowns(),
            threes,
            tables: self.tables,
        }
    }

    /// Plays fictitious play from the solution without overcalls; returns the ranges and their values.
    fn settle(&self, field: &Field<'_>) -> (Lines, Valued) {
        let (pushes, calls) = self.spot.ranges();
        let clean = |ranges: Vec<Vec<f64>>| -> Vec<Vec<f64>> {
            ranges
                .into_iter()
                .map(|range| {
                    range
                        .into_iter()
                        .map(|play| if play < STARTING { 0.0 } else { play })
                        .collect()
                })
                .collect()
        };
        let mut lines = Lines {
            pushes: clean(pushes),
            calls: clean(calls),
            overs: vec![vec![0.0; CLASSES]; field.triples.len()],
        };
        for round in 0..ROUNDS {
            let values = field.evaluate(&lines);
            let weight = f64::from(u32::try_from(round).unwrap_or(u32::MAX));
            let size = AVERAGING / (weight + AVERAGING + 1.0 + HEAD_START);
            let over = Step::new(if round == 0 { 1.0 } else { size });
            lines = lines.toward(&values, (&Step::new(size), &over), self.spot.forced());
        }
        let values = field.evaluate(&lines);
        (lines, values)
    }
}

/// Ranges of every decision: the shoves, the calls and the overcalls.
struct Lines {
    /// Shove of every opener but the big blind.
    pushes: Vec<Vec<f64>>,
    /// Call of every pair, in the order of the pairs.
    calls: Vec<Vec<f64>>,
    /// Overcall of every triple, in the order of the triples.
    overs: Vec<Vec<f64>>,
}

impl Lines {
    /// Returns the ranges moved toward the best responses: the overcalls by their own step.
    fn toward(&self, values: &Valued, steps: (&Step, &Step), forced: bool) -> Self {
        let (step, over) = steps;
        let moved =
            |ranges: &[Vec<f64>], answers: &[(Vec<f64>, f64)], by: &Step| -> Vec<Vec<f64>> {
                ranges
                    .iter()
                    .zip(answers)
                    .map(|(range, answer)| by.moved(range, answer).0)
                    .collect()
            };
        let mut pushes = moved(&self.pushes, &values.pushes, step);
        if forced {
            pushes[0].clone_from(&self.pushes[0]);
        }
        Self {
            pushes,
            calls: moved(&self.calls, &values.calls, step),
            overs: moved(&self.overs, &values.overs, over),
        }
    }
}

/// Values of every decision: the value of playing each class, and of folding.
struct Valued {
    /// Value of every player before the cards are dealt.
    start: Vec<f64>,
    /// Values of the shoves.
    pushes: Vec<(Vec<f64>, f64)>,
    /// Values of the calls.
    calls: Vec<(Vec<f64>, f64)>,
    /// Values of the overcalls.
    overs: Vec<(Vec<f64>, f64)>,
}

/// Values of the players after every way an all-in of three players ends.
struct Threes {
    /// Shover, caller and overcaller.
    players: [usize; 3],
}

impl Threes {
    /// Creates the all-ins of three players.
    const fn new(players: [usize; 3]) -> Self {
        Self { players }
    }

    /// Returns the values of every entry: each strict order, then each tie less its orders' mean.
    fn values(&self, table: &impl Outcomes) -> Vec<Vec<f64>> {
        let orders: Vec<Vec<f64>> = ORDERS
            .iter()
            .map(|order| {
                let ranking: Vec<Vec<usize>> =
                    order.iter().map(|&role| vec![self.players[role]]).collect();
                table.allin(&ranking)
            })
            .collect();
        let ties = TIES.iter().map(|groups| {
            let ranking: Vec<Vec<usize>> = groups
                .iter()
                .map(|group| group.iter().map(|&role| self.players[role]).collect())
                .collect();
            let rank = |role: usize| {
                groups
                    .iter()
                    .position(|group| group.contains(&role))
                    .unwrap_or(0)
            };
            let fitting: Vec<usize> = ORDERS
                .iter()
                .enumerate()
                .filter(|(_, order)| {
                    rank(order[0]) <= rank(order[1]) && rank(order[1]) <= rank(order[2])
                })
                .map(|(at, _)| at)
                .collect();
            let tied = table.allin(&ranking);
            tied.iter()
                .enumerate()
                .map(|(player, value)| {
                    let mean = fitting
                        .iter()
                        .map(|&order| orders[order][player])
                        .sum::<f64>();
                    value - mean / f64::from(u32::try_from(fitting.len()).unwrap_or(1))
                })
                .collect::<Vec<f64>>()
        });
        orders.clone().into_iter().chain(ties).collect()
    }
}

/// What the cards of the classes do: pairs, heads-up equities and ties, and the triples.
struct Hands {
    /// Pairs of combos without a shared card.
    pairs: Square,
    /// Heads-up equity of the row against the column.
    wins: Square,
    /// Chance that the row and the column tie.
    ties: Square,
    /// Pairs of combos of every row, summed.
    sums: Vec<f64>,
    /// Combos of every class.
    combos: Vec<f64>,
    /// Weight of the triples of every two hands of the shover and the caller, at least the smallest.
    mass: Vec<f64>,
}

/// Tables of the deck and the outcome tables, from which the hands are made.
struct Kit<'tables> {
    /// Pairs of combos, heads-up equities, ties and combos of every class.
    deck: (Square, Square, Square, Vec<f64>),
    /// Outcome tables of 3-way all-ins.
    tables: &'tables dyn Triples,
}

impl Kit<'_> {
    /// Returns the hands: what the cards do, the triples of every two hands weighed.
    fn hands(&self) -> Hands {
        let (pairs, wins, ties, combos) = self.deck.clone();
        let tables = self.tables;
        let sums = pairs.times(&vec![1.0; CLASSES]);
        let mass = tables
            .against(&vec![1.0; CLASSES])
            .iter()
            .map(|cell| cell[..STRICT].iter().sum::<f64>().max(EMPTY))
            .collect();
        Hands {
            pairs,
            wins,
            ties,
            sums,
            combos,
            mass,
        }
    }
}

/// Everything a round needs that the ranges do not change.
struct Field<'tables> {
    /// Number of players.
    players: usize,
    /// Pairs of an opener and a player behind him.
    pairs: Vec<(usize, usize)>,
    /// Triples of an opener, a caller and a player behind them.
    triples: Vec<[usize; 3]>,
    /// What the cards do.
    deck: Hands,
    /// Values of the players when everybody folds to one of them.
    steals: Vec<Vec<f64>>,
    /// Values after the showdown of every pair.
    showdowns: Vec<Showdown>,
    /// Values after every way the all-in of every triple ends.
    threes: Vec<Vec<Vec<f64>>>,
    /// Outcome tables.
    tables: &'tables dyn Triples,
}

/// Values once an opener shoved and a caller called, for every player behind who acts next.
struct Chain {
    /// Values of the players for every two hands when each player behind acts next, the showdown last.
    values: Vec<Vec<f64>>,
    /// Chance that each player behind overcalls, for every two hands.
    chances: Vec<Vec<f64>>,
}

/// Range with the hands played rarely left out.
struct Rare<'range> {
    /// How often every class plays.
    range: &'range [f64],
}

impl Rare<'_> {
    /// Returns the range with the hands played less often than the rare ones at zero.
    fn kept(&self) -> Vec<f64> {
        self.range
            .iter()
            .map(|&play| if play < RARE { 0.0 } else { play })
            .collect()
    }
}

impl Field<'_> {
    /// Returns the values of every decision against the ranges.
    fn evaluate(&self, lines: &Lines) -> Valued {
        let chains: Vec<Chain> = (0..self.pairs.len())
            .map(|pair| self.chain(lines, pair))
            .collect();
        let called: Vec<(f64, Vec<f64>)> = chains
            .iter()
            .enumerate()
            .map(|(pair, chain)| self.called(lines, pair, chain))
            .collect();
        let nodes = self.nodes(lines, &called);
        Valued {
            start: nodes[0].clone(),
            pushes: (0..self.players - 1)
                .map(|opener| {
                    (
                        self.shove(lines, opener, &chains),
                        nodes[opener + 1][opener],
                    )
                })
                .collect(),
            calls: self
                .pairs
                .iter()
                .enumerate()
                .map(|(pair, &(opener, caller))| {
                    let fold = self.after(opener, caller + 1, &called)[caller];
                    (self.call(lines, pair, &chains[pair]), fold)
                })
                .collect(),
            overs: (0..self.triples.len())
                .map(|triple| self.over(lines, triple, &chains))
                .collect(),
        }
    }

    /// Returns the chain of a pair: the values when each player behind acts next.
    fn chain(&self, lines: &Lines, pair: usize) -> Chain {
        let (opener, caller) = self.pairs[pair];
        let mut values = vec![self.showdown(pair)];
        let mut chances = Vec::new();
        for third in (caller + 1..self.players).rev() {
            let triple = self.triple([opener, caller, third]);
            let over = Rare {
                range: &lines.overs[triple],
            }
            .kept();
            let (value, chance) = self.overcalled(triple, &over, &values[0]);
            values.insert(0, value);
            chances.insert(0, chance);
        }
        Chain { values, chances }
    }

    /// Returns the values of the players after the showdown of a pair, for every two hands.
    fn showdown(&self, pair: usize) -> Vec<f64> {
        let showdown = &self.showdowns[pair];
        let hands = &self.deck;
        (0..self.players)
            .flat_map(|player| {
                (0..CLASSES * CLASSES).map(move |cell| {
                    let (shover, caller) = (cell / CLASSES, cell % CLASSES);
                    showdown.end(
                        player,
                        hands.wins.at(shover, caller),
                        hands.ties.at(shover, caller),
                    )
                })
            })
            .collect()
    }

    /// Returns the values when a player may overcall before the next one acts, and his chance to.
    fn overcalled(&self, triple: usize, over: &[f64], next: &[f64]) -> (Vec<f64>, Vec<f64>) {
        let sums = self.tables.against(over);
        let mass = &self.deck.mass;
        let chance: Vec<f64> = sums
            .iter()
            .zip(mass)
            .map(|(sum, total)| (sum[..STRICT].iter().sum::<f64>() / total).min(1.0))
            .collect();
        let threes = &self.threes[triple];
        let (sums, chance_of) = (&sums, &chance);
        let values = (0..self.players)
            .flat_map(|player| {
                (0..CLASSES * CLASSES).map(move |cell| {
                    let paid: f64 = (0..ENTRIES)
                        .map(|entry| threes[entry][player] * sums[cell][entry])
                        .sum();
                    let rest = (1.0 - chance_of[cell]) * next[player * CLASSES * CLASSES + cell];
                    paid / mass[cell] + rest
                })
            })
            .collect();
        (values, chance)
    }

    /// Returns the chance that the caller of a pair calls, and the values of the players once he has.
    fn called(&self, lines: &Lines, pair: usize, chain: &Chain) -> (f64, Vec<f64>) {
        let (opener, _) = self.pairs[pair];
        let (push, call) = (&lines.pushes[opener], &lines.calls[pair]);
        let reached = self.deck.pairs.times(call);
        let pushed: Vec<f64> = push.iter().map(|play| play + SMALLEST).collect();
        let dot = |one: &[f64], two: &[f64]| {
            one.iter()
                .zip(two)
                .map(|(left, right)| left * right)
                .sum::<f64>()
        };
        let chance = dot(&pushed, &reached) / dot(&pushed, &self.deck.sums);
        let weights: Vec<f64> = (0..CLASSES * CLASSES)
            .map(|cell| {
                let (shover, caller) = (cell / CLASSES, cell % CLASSES);
                push[shover] * self.deck.pairs.at(shover, caller) * call[caller]
            })
            .collect();
        let total: f64 = weights.iter().sum();
        let first = &chain.values[0];
        let values = (0..self.players)
            .map(|player| {
                let block = &first[player * CLASSES * CLASSES..(player + 1) * CLASSES * CLASSES];
                dot(&weights, block) / total.max(SMALLEST)
            })
            .collect();
        (chance, values)
    }

    /// Returns the values when it is folded to every player in turn.
    fn nodes(&self, lines: &Lines, called: &[(f64, Vec<f64>)]) -> Vec<Vec<f64>> {
        let total: f64 = self.deck.combos.iter().sum();
        let mut nodes = vec![self.steals[self.players - 1].clone()];
        for opener in (0..self.players - 1).rev() {
            let shoves = lines.pushes[opener]
                .iter()
                .zip(&self.deck.combos)
                .map(|(play, count)| play * count)
                .sum::<f64>()
                / total;
            let pushed = self.after(opener, opener + 1, called);
            let node = pushed
                .iter()
                .zip(&nodes[0])
                .map(|(shoved, folded)| shoves.mul_add(*shoved, (1.0 - shoves) * folded))
                .collect();
            nodes.insert(0, node);
        }
        nodes
    }

    /// Returns the values after the opener shoves and the players before `from` fold.
    fn after(&self, opener: usize, from: usize, called: &[(f64, Vec<f64>)]) -> Vec<f64> {
        let mut values = vec![0.0; self.players];
        let mut folded = 1.0;
        for caller in from..self.players {
            let (chance, ended) = &called[self.pair(opener, caller)];
            for (value, end) in values.iter_mut().zip(ended) {
                *value = (folded * chance).mul_add(*end, *value);
            }
            folded *= 1.0 - chance;
        }
        values
            .iter()
            .zip(&self.steals[opener])
            .map(|(value, stolen)| folded.mul_add(*stolen, *value))
            .collect()
    }

    /// Returns the value of shoving every class for the opener.
    fn shove(&self, lines: &Lines, opener: usize, chains: &[Chain]) -> Vec<f64> {
        let mut gains = vec![0.0_f64; CLASSES];
        let mut folded = vec![1.0_f64; CLASSES];
        for caller in opener + 1..self.players {
            let pair = self.pair(opener, caller);
            let call = &lines.calls[pair];
            let first = &chains[pair].values[0][opener * CLASSES * CLASSES..];
            for shover in 0..CLASSES {
                let row = (0..CLASSES)
                    .map(|other| (self.deck.pairs.at(shover, other) * call[other], other));
                let (reach, worth) =
                    row.fold((0.0_f64, 0.0_f64), |(reach, worth), (weight, other)| {
                        (
                            reach + weight,
                            weight.mul_add(first[shover * CLASSES + other], worth),
                        )
                    });
                let sum = self.deck.sums[shover];
                gains[shover] = folded[shover].mul_add(worth / sum, gains[shover]);
                folded[shover] *= 1.0 - reach / sum;
            }
        }
        gains
            .iter()
            .zip(&folded)
            .map(|(gain, left)| left.mul_add(self.steals[opener][opener], *gain))
            .collect()
    }

    /// Returns the value of calling with every class for the caller of a pair.
    fn call(&self, lines: &Lines, pair: usize, chain: &Chain) -> Vec<f64> {
        let (opener, caller) = self.pairs[pair];
        let push = &lines.pushes[opener];
        let first = &chain.values[0][caller * CLASSES * CLASSES..];
        (0..CLASSES)
            .map(|hand| {
                let column = (0..CLASSES).map(|shover| {
                    (
                        self.deck.pairs.at(shover, hand) * (push[shover] + SMALLEST),
                        shover,
                    )
                });
                let (reach, worth) =
                    column.fold((0.0_f64, 0.0_f64), |(reach, worth), (weight, shover)| {
                        (
                            reach + weight,
                            weight.mul_add(first[shover * CLASSES + hand], worth),
                        )
                    });
                worth / reach
            })
            .collect()
    }

    /// Returns the value of overcalling with every class for the third player of a triple, and of folding.
    fn over(&self, lines: &Lines, triple: usize, chains: &[Chain]) -> (Vec<f64>, f64) {
        let [opener, caller, third] = self.triples[triple];
        let pair = self.pair(opener, caller);
        let chain = &chains[pair];
        let push = Rare {
            range: &lines.pushes[opener],
        }
        .kept();
        let call = Rare {
            range: &lines.calls[pair],
        }
        .kept();
        let matrix: Vec<f64> = (0..CLASSES * CLASSES)
            .map(|cell| {
                let reach: f64 = chain.chances[..third - caller - 1]
                    .iter()
                    .map(|chance| 1.0 - chance[cell])
                    .product();
                push[cell / CLASSES] * call[cell % CLASSES] * reach
            })
            .collect();
        let fold = self.folded(&matrix, &chain.values[third - caller], third);
        let sums = self.tables.behind(&matrix);
        let threes = &self.threes[triple];
        let gains = sums
            .iter()
            .map(|sum| {
                let total: f64 = sum[..STRICT].iter().sum();
                let worth: f64 = (0..ENTRIES)
                    .map(|entry| threes[entry][third] * sum[entry])
                    .sum();
                if total > EMPTY {
                    worth / total
                } else {
                    fold - 1.0
                }
            })
            .collect();
        (gains, fold)
    }

    /// Returns the value of folding for a player behind the caller, over the hands that reach him.
    fn folded(&self, matrix: &[f64], after: &[f64], player: usize) -> f64 {
        let block = &after[player * CLASSES * CLASSES..];
        let (reach, worth) =
            matrix
                .iter()
                .enumerate()
                .fold((0.0_f64, 0.0_f64), |(reach, worth), (cell, share)| {
                    let weight = self.deck.pairs.at(cell / CLASSES, cell % CLASSES) * share;
                    (reach + weight, weight.mul_add(block[cell], worth))
                });
        worth / f64::max(reach, SMALLEST)
    }

    /// Returns the index of the pair of an opener and a caller.
    fn pair(&self, opener: usize, caller: usize) -> usize {
        self.pairs
            .iter()
            .position(|&pair| pair == (opener, caller))
            .unwrap_or_default()
    }

    /// Returns the index of a triple.
    fn triple(&self, players: [usize; 3]) -> usize {
        self.triples
            .iter()
            .position(|&triple| triple == players)
            .unwrap_or_default()
    }
}

#[cfg(test)]
mod tests {
    use super::{Overcalls, ThreeWay, Triples};
    use crate::domain::cards::{CLASSES, Classes, Grid};
    use crate::domain::game::{Choice, Deck, Equilibrium, Spot};
    use crate::domain::icm::Prizes;
    use crate::domain::table::{Bounties, Prized, Table};
    use crate::domain::tables::{Embedded, Showdowns};

    /// Outcome tables where every strict order weighs one and nobody ties.
    fn even() -> ThreeWay {
        let cells = CLASSES * CLASSES * CLASSES;
        ThreeWay::new([
            vec![1.0; cells],
            vec![0.0; cells],
            vec![0.0; cells],
            vec![0.0; cells],
        ])
    }

    fn spot(stacks: &[f64], posted: &[f64]) -> Spot {
        let table = Table::new(
            stacks.to_vec(),
            posted.to_vec(),
            Box::new(Prized::new(
                Prizes::new(vec![4.0, 3.0, 2.0]),
                Bounties::new(0.945, true),
            )),
        );
        let deck = Deck::new(
            Grid.pairs(),
            Embedded.wins(),
            Embedded.ties(),
            Grid.combos(),
        );
        Spot::new(table, deck, false)
    }

    fn three() -> Spot {
        spot(&[12000.0, 8000.0, 7000.0], &[150.0, 750.0, 1350.0])
    }

    #[test]
    fn decisions_are_the_shoves_the_calls_then_the_overcalls() {
        let decisions = Overcalls::new(three(), &even()).solve();
        let keys: Vec<&[usize]> = decisions.iter().map(Choice::key).collect();
        assert_eq!(
            keys,
            [&[0][..], &[1], &[0, 1], &[0, 2], &[1, 2], &[0, 1, 2]]
        );
    }

    #[test]
    fn heads_up_has_nobody_to_overcall() {
        let heads_up = spot(&[9000.0, 6000.0], &[750.0, 1350.0]);
        let decisions = Overcalls::new(heads_up, &even()).solve();
        let keys: Vec<&[usize]> = decisions.iter().map(Choice::key).collect();
        assert_eq!(keys, [&[0][..], &[0, 1]]);
    }

    #[test]
    fn tables_are_read_by_the_roles_of_every_entry() {
        let cell = |hands: [usize; 3]| (hands[0] * CLASSES + hands[1]) * CLASSES + hands[2];
        let marked = |cells: &[(usize, f32)]| {
            let mut block = vec![0.0_f32; CLASSES * CLASSES * CLASSES];
            for &(at, mark) in cells {
                block[at] = mark;
            }
            block
        };
        let tables = ThreeWay::new([
            marked(&[(cell([1, 3, 2]), 2.0), (cell([3, 1, 2]), 5.0)]),
            marked(&[(cell([1, 3, 2]), 3.0), (cell([2, 3, 1]), 7.0)]),
            marked(&[(cell([2, 1, 3]), 4.0)]),
            marked(&[(cell([1, 2, 3]), 6.0)]),
        ]);
        let hands = [1, 2, 3];
        let read: Vec<f64> = [1, 4, 7, 8, 10, 12, 0]
            .iter()
            .map(|&entry| tables.weight(entry, hands))
            .collect();
        assert_eq!(read, [2.0, 5.0, 3.0, 7.0, 4.0, 6.0, 0.0]);
    }

    #[test]
    fn players_start_with_their_values_with_overcalls() {
        let start = Overcalls::new(three(), &even()).start();
        let plain = three().start();
        assert_eq!(start.len(), 3);
        assert!(
            start
                .iter()
                .zip(&plain)
                .any(|(with, without)| (with - without).abs() > 1e-6)
        );
    }

    /// Even tables where no triple holds aces: an overcaller of aces never meets a shover and a caller.
    fn without_aces() -> ThreeWay {
        let cells = CLASSES * CLASSES * CLASSES;
        let orders = (0..cells)
            .map(|cell| {
                let hands = [
                    cell / (CLASSES * CLASSES),
                    cell / CLASSES % CLASSES,
                    cell % CLASSES,
                ];
                if hands.contains(&0) { 0.0 } else { 1.0 }
            })
            .collect();
        ThreeWay::new([orders, vec![0.0; cells], vec![0.0; cells], vec![0.0; cells]])
    }

    #[test]
    fn overcaller_who_meets_nobody_values_the_fold_less_one() {
        let decisions = Overcalls::new(three(), &without_aces()).solve();
        let over = decisions
            .iter()
            .find(|decision| decision.key() == [0, 1, 2]);
        assert!(
            over.is_some_and(|decision| (decision.gain()[0] - decision.fold() + 1.0).abs() < 1e-12)
        );
    }

    #[test]
    fn first_player_all_in_from_posting_always_shoves_with_overcalls() {
        let table = Table::new(
            vec![800.0, 20000.0, 9000.0],
            vec![800.0, 175.0, 1575.0],
            Box::new(Prized::new(
                Prizes::new(vec![4.0, 3.0, 2.0]),
                Bounties::new(0.945, true),
            )),
        );
        let deck = Deck::new(
            Grid.pairs(),
            Embedded.wins(),
            Embedded.ties(),
            Grid.combos(),
        );
        let decisions = Overcalls::new(Spot::new(table, deck, true), &even()).solve();
        let opener = decisions.iter().find(|decision| decision.key() == [0]);
        assert!(opener.is_some_and(|decision| {
            decision
                .play()
                .iter()
                .all(|play| (play - 1.0).abs() < 1e-12)
        }));
    }

    /// Tables where aces end best three times as often as any other hand.
    fn strong_aces() -> ThreeWay {
        let cells = CLASSES * CLASSES * CLASSES;
        let orders = (0..cells)
            .map(|cell| if cell < CLASSES * CLASSES { 3.0 } else { 1.0 })
            .collect();
        ThreeWay::new([orders, vec![0.0; cells], vec![0.0; cells], vec![0.0; cells]])
    }

    /// Combos played, value of folding and value of playing aces at every decision of strong aces.
    const STRONG_ACES: [(&[usize], f64, f64, f64); 6] = [
        (
            &[0],
            803.662_344_187_099_4,
            4.053_029_514_905_555,
            4.691_570_788_253_841,
        ),
        (
            &[1],
            1_181.600_916_760_147_4,
            3.365_629_006_617_939_3,
            4.247_154_553_099,
        ),
        (
            &[0, 1],
            322.833_834_021_332_34,
            3.431_666_956_989_702_5,
            4.349_669_142_000_645_5,
        ),
        (
            &[0, 2],
            522.706_039_591_133_4,
            3.119_560_445_491_12,
            4.073_243_815_751_098,
        ),
        (
            &[1, 2],
            804.977_406_459_419_6,
            3.091_294_436_586_516,
            4.097_706_767_912_391,
        ),
        (
            &[0, 1, 2],
            6.0,
            3.293_621_509_079_762_3,
            3.700_085_770_811_964,
        ),
    ];

    #[test]
    fn strong_aces_settle_on_known_values() {
        let decisions = Overcalls::new(three(), &strong_aces()).solve();
        let close = |one: f64, other: f64| (one - other).abs() < 1e-9;
        for (decision, (key, combos, fold, aces)) in decisions.iter().zip(STRONG_ACES) {
            let played = decision.play().iter().zip(Grid.combos());
            let share = played.map(|(play, count)| play * count).sum::<f64>();
            assert_eq!(decision.key(), key);
            assert!(close(share, combos), "{key:?} {share}");
            assert!(close(decision.fold(), fold), "{key:?}");
            assert!(close(decision.gain()[0], aces), "{key:?}");
        }
    }
}
