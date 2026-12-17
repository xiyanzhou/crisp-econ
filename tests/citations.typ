#import "/lib.typ": *
#show: econ-paper.with(bibliography-style: sys.inputs.at("style", default: auto))

@miller1 @miller2. @miller1[5]. @four. @five. @eleven. @ed. @book. @ch.
@inbook. @report. @thesis. @note. @misc. @online. @site.
#cite(<miller2>, form: "prose") and #cite(<five>, form: "prose").

#bibliography("references.bib")
