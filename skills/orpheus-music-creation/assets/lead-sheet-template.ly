\version "2.24.3"
\language "english"
\header { title = "Light on the Water" subtitle = "Lead-sheet starting example" composer = "Orpheus Music Creation" tagline = ##f }
melody = \absolute {
  \key c \major \time 4/4 \tempo "Warmly" 4 = 88
  c'4 e' g' e' | f'4 a' g' f' | e'4 d' d'2 | c'1 \bar "|."
}
words = \lyricmode { Light on the wa -- ter, stars in the sky, lead me home. }
harmony = \chordmode { c1 f1 g1:7 c1 }
\score {
  <<
    \new ChordNames \harmony
    \new Staff \with { midiInstrument = "flute" } << \new Voice = "tune" \melody >>
    \new Lyrics \lyricsto "tune" \words
  >>
  \layout { }
  \midi { }
}
