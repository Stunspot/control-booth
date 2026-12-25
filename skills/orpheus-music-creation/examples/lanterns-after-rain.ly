\version "2.24.3"
\language "english"
#(set-global-staff-size 17)
\header {
  title = "Lanterns After Rain"
  subtitle = "A miniature for flute and piano in D minor"
  composer = "Nova · Orpheus Music Creation"
  tagline = ##f
}
\paper { #(set-paper-size "a4") }
global = { \key d \minor \time 3/4 \tempo "Andante, gently moving" 4 = 84 }
fluteMusic = \absolute {
  \mark \default d''4\mp( f''8 e'' d''4) | a''2( g''4) |
  f''4( e''8 d'' cs''4) | e''2 r4 \breathe |
  d''4( f''8 g'' a''4) | bf''2( a''4) |
  g''4( f'' e'') | cs''2 r4 \breathe |
  \barNumberCheck #9
  \mark \default f''4\mf( a''8 g'' f''4) | e''4( g'' bf'') |
  a''4( g''8 f'' e''4) | e''2 r4 \breathe |
  \barNumberCheck #13
  \mark \default d''4\mp( f''8 e'' d''4) | g''4( bf'' a'') |
  g''4\>( e'' cs'') | d''2.\! \bar "|."
}
pianoRight = \absolute {
  <f' a'>4\p <f' a'> <f' a'> | <g' bf'> <g' bf'> <g' bf'> |
  <f' a'> <f' a'> <e' g'> | <e' a'> <e' a'> <e' a'> |
  <f' a'> <f' a'> <f' a'> | <f' bf'> <f' bf'> <f' bf'> |
  <g' bf'> <g' bf'> <g' bf'> | <e' a'> <e' a'> <e' a'> |
  \barNumberCheck #9
  <f' a'>4\mp <f' a'> <f' a'> | <g' c''> <g' c''> <g' c''> |
  <f' a'> <f' a'> <f' a'> | <e' a'> <e' a'> <e' a'> |
  \barNumberCheck #13
  <f' a'>4\p <f' a'> <f' a'> | <g' bf'> <g' bf'> <g' bf'> |
  <e' a'>4\> <e' a'> <e' a'> | <f' a'>2.\! \bar "|."
}
pianoLeft = \absolute {
  d4\p a f | g d' bf | d a a, | a, e a |
  d a f | bf, f bf | g d' bf | a, e a |
  \barNumberCheck #9
  f4\mp c' a | c g e | bf, f bf | a, e a |
  \barNumberCheck #13
  d4\p a f | g d' bf | a,4\> e a | d2.\! \bar "|."
}
% Shared sources keep full score, parts and MIDI in agreement.
% To transpose this whole example up a tone, replace each transpose d d with d e.
flute = \transpose d d { \global \fluteMusic }
rightHand = \transpose d d { \global \pianoRight }
leftHand = \transpose d d { \global \clef bass \pianoLeft }
pianoStaves = \new PianoStaff \with { instrumentName = "Piano" shortInstrumentName = "Pno." } <<
  \new Staff \with { midiInstrument = "acoustic grand" } \rightHand
  \new Staff \with { midiInstrument = "acoustic grand" } \leftHand
>>
\book {
  \score {
    <<
      \new Staff \with { instrumentName = "Flute" shortInstrumentName = "Fl." midiInstrument = "flute" } \flute
      \pianoStaves
    >>
    \layout { }
    \midi { }
  }
}
\book {
  \bookOutputSuffix "flute"
  \header { title = "Lanterns After Rain" subtitle = "Flute part" composer = "Nova · Orpheus Music Creation" instrument = "Flute" tagline = ##f }
  \score { \new Staff \flute \layout { } }
}
\book {
  \bookOutputSuffix "piano"
  \header { title = "Lanterns After Rain" subtitle = "Piano part" composer = "Nova · Orpheus Music Creation" instrument = "Piano" tagline = ##f }
  \score {
    \new PianoStaff \with { instrumentName = "Piano" shortInstrumentName = "Pno." } <<
      \new Staff << \rightHand { \mark #1 s2.*8 \mark #2 s2.*4 \mark #3 s2.*4 } >>
      \new Staff \leftHand
    >>
    \layout { }
  }
}
