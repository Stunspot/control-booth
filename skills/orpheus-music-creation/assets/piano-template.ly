\version "2.24.3"
\language "english"
\header { title = "An Open Window" subtitle = "Piano starting example" composer = "Orpheus Music Creation" tagline = ##f }
global = { \key c \major \time 3/4 \tempo "Simply" 4 = 96 }
upper = \absolute {
  \global c''4\mp( e'' g'') | f''2( e''4) | d''4( f'' a'') | g''2 r4 |
  \barNumberCheck #5
  e''4( g'' b'') | a''2( f''4) | g''4( f'' d'') | c''2. \bar "|."
}
lower = \absolute {
  \global \clef bass c4\p <e g> <e g> | f <a c'> <a c'> |
  d <f a> <f a> | g, <b d'> <b d'> |
  \barNumberCheck #5
  c4 <e g> <e g> | f <a c'> <a c'> | g, <b d'> <b d'> | <c e g>2. \bar "|."
}
\score {
  \new PianoStaff <<
    \new Staff \with { midiInstrument = "acoustic grand" } \upper
    \new Staff \with { midiInstrument = "acoustic grand" } \lower
  >>
  \layout { }
  \midi { }
}
