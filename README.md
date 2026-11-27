# Python Chess Engine

A chess engine written from scratch in pure Python, together with **Heracles**, a search bot built on top of it and a small Tkinter GUI to play against it.

The goal of this project is to have everything hand-made: board representation, legal move generation, position hashing, evaluation functions, move ordering and an alpha-beta search with iterative deepening. It is done only with the Python standard library. The only exceptions allowed are math, time and Tkinter for the GUI.


> The source code and its comments are written in Spanish. A Spanish version of this document is available in [`LEEME.md`](LEEME.md).

## Features

- **Full chess rules**: castling, en passant, promotion (all four pieces), check, checkmate, stalemate, threefold repetition and the 50-move rule.
- **Legal move generation** based on pin and check detection, with precomputed attack tables for every square.
- **Incremental make/unmake** of moves: material score, position hash, check status and castling / en passant rights are updated as moves are played and restored when undone.
- **Prime-product position hashing**: each position gets a unique integer key built from prime powers (fundamental theorem of arithmetic), updated incrementally.
- **Three evaluation functions**: material only, a heuristic one (mobility, pins, pawn advancement, king safety) and a tapered piece-square-table evaluation (the one the bot plays with).
- **Search (Heracles)**:
  - Alpha-beta pruning with a transposition table (exact / lower-bound / upper-bound entries)
  - Quiescence search (captures and promotions, every move when in check)
  - Iterative deepening with a time limit and optional multi-variation search
  - Killer moves and history heuristic
  - Principal variation reuse between iterations
  - Mate-distance scoring (`1000 - ply`)
  - Immediate return when there is only one legal move
- **Graphical interface** (Tkinter): click to move, highlighted legal moves, promotion dialog and end-of-game dialogs.

## Requirements

- Python 3.8 or newer
- Tkinter (included with most Python installers; on Debian/Ubuntu install it with `sudo apt install python3-tk`)

No `pip install` is needed.

## Usage

Run the game from the project folder:

```bash
python hVSb.py
```

- You play **white**; Heracles (the bot) plays **black**.
- Click one of your pieces to select it (yellow); its legal destinations are highlighted (orange). Click a destination to move.
- When a pawn reaches the last rank, a dialog asks which piece to promote to.
- The bot thinks for up to **30 seconds** per move. The console prints the search depth, evaluation and the principal variation it found.
- A dialog announces checkmate, stalemate, draw by repetition or draw by the 50-move rule.

Moves are lists of the form `[piece, origin, destination, promotion]`, and squares are indices `0..63` (see [Board representation](#board-representation)).

## Project structure

| File | Purpose |
|---|---|
| `hVSb.py` | **Entry point.** Tkinter GUI for human vs bot, game loop and end-of-game detection. |
| `heraclesbot.py` | The bot: alpha-beta search, quiescence search, transposition table, killer / history heuristics and iterative deepening. |
| `reglas.py` | The `Posicion` class: legal move generation, check and pin detection, `mover` / `deshacerMovimiento` (make / unmake), position key. |
| `orderings.py` | Move-ordering heuristics (versions V1 to V6; V6 is the one used by the search). |
| `evaluaciones.py` | Evaluation functions: static material, `evaluacionV2` (heuristic) and `evaluacionV3` (piece-square tables, tapered). |
| `tablasEvaluacion.py` | Piece-square tables for opening and endgame; black tables are mirrored from white. |
| `tablasAtaque.py` | Precomputed attack tables (rays in 8 directions, knight, king, pawns) for each of the 64 squares. |
| `tablasPrimos.py` | The first 64 primes and their precomputed powers, used for position hashing. |
| `tablero.py` | Initial position and initial hash values. |
| `piezas.py` | Piece codes and material values. |

## How it works

### Board representation

The board is a flat list of 64 integers. Square index = `file + 8 * rank`, so `0` is a1, `7` is h1, `56` is a8 and `63` is h8.

Each piece is a two-digit number: the **tens digit is the colour** (`1` white, `2` black) and the **units digit is the piece type**.

| Type | King | Queen | Bishop | Knight | Rook | Pawn |
|---|---|---|---|---|---|---|
| Digit | 1 | 2 | 3 | 4 | 5 | 6 |
| Material value | 0 | 9 | 3 | 3 | 5 | 1 |

So `16` is a white pawn, `24` is a black knight and `0` is an empty square. Colour is recovered with `piece // 10` and type with `piece % 10`.

### Position state

A `Posicion` stores the board, side to move, castling rights (a 5-flag tuple per side), en passant flags, check status, last move and last capture, the 50-move counter, a stack of history entries for undoing moves, the incremental material score and the position hash.

The position key used for repetition detection and the transposition table combines the hash, side to move, castling rights, en passant flags (and the last move when an en passant capture is possible).

### Position hashing

For each colour, the key is the product, over that colour's pieces, of `prime[square] ** pieceType`. Moving a piece divides by its old term and multiplies by the new one. Because prime factorisation is unique, two different piece placements never share a key.

### Evaluation

- `evaluarEstatica`: material only.
- `evaluacionV2`: material plus piece mobility (smoothed with a sigmoid), pawn advancement, pawn and king-shelter bonuses and a penalty for pinned pieces around the kings.
- `evaluacionV3` (**used by the bot**): material plus piece-square tables. Pawns and kings have separate opening and endgame tables, and the two are blended according to how many non-pawn pieces (kings included) remain on the board: `(n * opening + (16 - n) * endgame) / 16000 + material`.

Positive scores favour white and negative scores favour black. Checkmate is scored as `±(1000 - ply)`.

### Search

`heraclesbot.profiterativak` runs iterative deepening. It searches depths that increase in steps of `k1` up to the requested maximum, optionally finding `k2` distinct principal variations by excluding earlier best moves. If the time limit is hit mid-iteration, that partial iteration is discarded and the last completed one is used.

Inside each iteration, `alphaBeta`:

1. Detects draws by repetition and by the 50-move rule, and mate / stalemate.
2. Probes the transposition table and either returns, narrows the window, or reuses the stored best move.
3. At depth 0, calls `relajar`, a quiescence search that only explores captures and promotions (every move when in check) up to 8 extra plies.
4. Orders moves with `orderings.ordenarV6`, then moves the transposition-table move and any principal-variation moves to the front.
5. Records killer moves and history scores on beta cutoffs.

Move ordering in `ordenarV6` ranks: discovered check, promotion, captures (highest-value victim first), killer moves, checks, history score and finally centrality of the destination square.

### Search depth during a game

`hVSb.py` chooses the maximum depth as `floor(10 - log2(n))`, where `n` is the number of pieces with at least one legal move, summed over the last two positions. As pieces disappear and the position simplifies, the bot searches deeper. It then calls:

```python
heraclesbot.profiterativak(30, evaluaciones.evaluacionV3, posicion, profund, 2, 2, 0, True)
```

i.e. 30 seconds per move, depth step 2, 2 variations.

## Configuration

These values are set directly in the code:

| What | Where |
|---|---|
| Time per move (seconds), depth step, number of variations | the `profiterativak(...)` call in `hVSb.py` |
| Depth formula | `profund = math.floor(10 - math.log2(numpiezas))` in `hVSb.py` |
| Evaluation function used | second argument of that same call |
| Quiescence depth | the `8` passed to `relajar` in `alphaBeta` (`heraclesbot.py`) |
| Piece-square values | `tablasEvaluacion.py` |
| Board size / window title | `tamTablero` and `ventana.title(...)` in `hVSb.py` |

`heraclesbot.py` also contains commented-out benchmark loops at the bottom (fixed-depth alpha-beta and iterative deepening) that print nodes searched and transposition-table hit rate. Uncomment them to measure performance.

## Known limitations

- The human always plays white and the bot always plays black; there is no colour choice, bot-vs-bot mode or human-vs-human mode.
- No FEN loading, UCI protocol support or move list / PGN export.
- Draws by insufficient material are not detected.
- Pure Python, so search speed is far below that of compiled engines.
- `orderings.py` keeps older ordering versions (V1 to V5) and `heraclesbot.py` keeps `profiterativa1`; they are not used in the current game.

## Online

This bot is uploaded to the platform Lichess under the name "Heraclesbot". One can play against it in blitz and rapid whenever the bot is online.

## License

Released under the [MIT License](LICENSE).
