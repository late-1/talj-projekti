*** Settings ***
Resource  resource.robot
Suite Setup      Open Browser With Clipboard
Suite Teardown   Close Browser
Test Setup       Reset Application And Log In

*** Variables ***
${NOTES}  Read chapters 1-3.\nGood examples of naming.

*** Keywords ***
Open Browser With Clipboard
    Open And Configure Browser
    # copy bibtex needs a permission to use the clipboard
    @{permissions}=  Create List  clipboard-read  clipboard-write
    New Context  permissions=${permissions}
    New Page  about:blank

Reset Application And Log In
    Reset Application
    Submit Registration  maija  ${PASSWORD}  ${PASSWORD}

Add Article With Notes
    [Arguments]  ${notes}=${NOTES}
    Go To  ${HOME_URL}/add
    Fill Text  id=author  Martin, Robert
    Fill Text  id=title  Clean Code
    Fill Text  id=journal  Journal of Software
    Fill Text  id=year  2008
    Fill Text  id=notes  ${notes}
    Click  input[type="submit"]
    Get Text  .flash  *=  Reference added with the key martin2008

Open The Reference
    Go To  ${HOME_URL}/references
    Click  .reference-card >> nth=0

Only Box Should Be Open
    [Arguments]  ${open}
    # the notes box is the text field of the notes form
    FOR  ${box}  ${shown}  IN  bibtex  bibtex  citation  citation  notes-box  notes-text
        IF  $box == $open
            Get Element States  id=${shown}  contains  visible
            Get Attribute  [data-box="${box}"]  aria-expanded  ==  true
            Get Style  [data-box="${box}"]  text-decoration-line  ==  underline
        ELSE
            Get Element States  id=${shown}  contains  hidden
            Get Attribute  [data-box="${box}"]  aria-expanded  ==  false
        END
    END

Open The Notes
    Open The Reference
    Click  id=show-notes
    Get Element States  id=notes-text  contains  visible

Saved Notes Should Be
    [Arguments]  ${notes}
    Reload
    Click  id=show-notes
    Get Text  id=notes-text  ==  ${notes}

*** Test Cases ***
Notes field is a big box at the end of the form
    Go To  ${HOME_URL}/add
    ${key}=  Get BoundingBox  id=cite_key
    ${notes}=  Get BoundingBox  id=notes
    ${submit}=  Get BoundingBox  input[type="submit"]
    Should Be True  ${key}[y] + ${key}[height] <= ${notes}[y]
    Should Be True  ${notes}[y] + ${notes}[height] <= ${submit}[y]
    Should Be True  ${notes}[height] > ${key}[height] * 3
    Get Style  id=notes  border-top-style  ==  solid
    Get Style  id=notes  border-top-width  ==  1px
    Get Text  .notes-field .hint  ==  Only for you, not included in BibTeX.

Fields are shown and the other boxes are closed at first
    Add Article With Notes
    Open The Reference
    Get Element States  id=details  contains  visible
    Only Box Should Be Open  none
    # the buttons are in a row below the fields, bibtex at the left side
    ${details}=  Get BoundingBox  id=details
    ${bibtex}=  Get BoundingBox  id=show-bibtex
    ${apa}=  Get BoundingBox  id=show-citation
    ${notes}=  Get BoundingBox  id=show-notes
    Should Be True  ${details}[y] + ${details}[height] <= ${bibtex}[y]
    Should Be True  abs(${bibtex}[x] - ${details}[x]) < 2
    Should Be True  ${bibtex}[x] + ${bibtex}[width] < ${apa}[x]
    Should Be True  ${apa}[x] + ${apa}[width] < ${notes}[x]
    Should Be True  abs(${bibtex}[y] - ${apa}[y]) < 2 and abs(${apa}[y] - ${notes}[y]) < 2
    Get Text  id=show-bibtex  ==  bibtex
    Get Text  id=show-citation  ==  apa
    Get Text  id=show-notes  ==  notes

Buttons look like the more menu
    Add Article With Notes
    Open The Reference
    FOR  ${name}  IN  bibtex  citation  notes
        Get Style  id=show-${name}  border-top-style  ==  none
        Get Style  id=show-${name}  text-decoration-line  ==  none
        ${chevron}=  Evaluate JavaScript  id=show-${name}
        ...  (button) => getComputedStyle(button, "::after").borderRightWidth
        Should Be Equal  ${chevron}  1px
    END
    ${font}=  Get Style  id=data-title  font-size
    Get Style  id=show-bibtex  font-size  ==  ${font}

Only one box is open at a time
    Add Article With Notes
    Open The Reference
    Click  id=show-bibtex
    Only Box Should Be Open  bibtex
    Get Text  id=bibtex  *=  @article{martin2008,
    Click  id=show-citation
    Only Box Should Be Open  citation
    Get Text  id=citation  *=  Martin, Robert (2008). Clean Code.
    Click  id=show-notes
    Only Box Should Be Open  notes-box
    # the open box closes from its own button
    Click  id=show-notes
    Only Box Should Be Open  none

Notes keep their line breaks
    Add Article With Notes
    Open The Reference
    Click  id=show-notes
    Get Text  id=notes-text  ==  ${NOTES}

Reference without notes tells that there are none
    Add Article With Notes  notes=${EMPTY}
    Open The Reference
    Click  id=show-notes
    Get Text  id=notes-text  ==  ${EMPTY}
    Get Attribute  id=notes-text  placeholder  ==  No notes.

Notes are not in the BibTeX or the citation
    Add Article With Notes
    Open The Reference
    Click  id=show-bibtex
    Get Text  id=bibtex  not contains  chapters
    Click  id=show-citation
    Get Text  id=citation  not contains  chapters

Copy bibtex works while the BibTeX is closed
    Add Article With Notes
    Open The Reference
    Click  id=copy
    Get Text  id=copy  ==  copied
    ${clipboard}=  Evaluate JavaScript  ${None}  () => navigator.clipboard.readText()
    Should Start With  ${clipboard}  @article{martin2008,
    Should Not Contain  ${clipboard}  chapters

Notes are edited with the reference
    Add Article With Notes
    Open The Reference
    Click  id=edit
    Get Text  id=notes  ==  ${NOTES}
    Fill Text  id=notes  Only one line now
    Click  id=save
    Get Text  id=saved  ==  saved
    Click  id=cancel
    Click  id=show-notes
    Get Text  id=notes-text  ==  Only one line now

Notes are written and saved in the notes box
    Add Article With Notes  notes=${EMPTY}
    Open The Notes
    Fill Text  id=notes-text  First line\nSecond line
    Click  id=save-notes
    Get Text  .flash  ==  Notes saved
    # the page is loaded again with the notes box open
    Only Box Should Be Open  notes-box
    Get Text  id=notes-text  ==  First line\nSecond line
    Saved Notes Should Be  First line\nSecond line

Undo brings back the saved notes
    Add Article With Notes
    Open The Notes
    Fill Text  id=notes-text  Something else
    Click  id=undo-notes
    Get Text  id=notes-text  ==  ${NOTES}
    # undo saves nothing and the box stays open
    Only Box Should Be Open  notes-box
    Saved Notes Should Be  ${NOTES}

Undo empties the box when no notes are saved
    Add Article With Notes  notes=${EMPTY}
    Open The Notes
    Fill Text  id=notes-text  Not saved
    Click  id=undo-notes
    Get Text  id=notes-text  ==  ${EMPTY}

Notes that are not saved are lost
    Add Article With Notes
    Open The Notes
    Fill Text  id=notes-text  Not saved
    Click  id=back
    Open The Notes
    Get Text  id=notes-text  ==  ${NOTES}

Save is below bibtex and undo below apa
    Add Article With Notes
    Open The Notes
    ${bibtex}=  Get BoundingBox  id=show-bibtex
    ${apa}=  Get BoundingBox  id=show-citation
    ${notes}=  Get BoundingBox  id=notes-text
    ${save}=  Get BoundingBox  id=save-notes
    ${undo}=  Get BoundingBox  id=undo-notes
    Should Be True  abs(${save}[x] - ${bibtex}[x]) < 1
    Should Be True  abs(${undo}[x] - ${apa}[x]) < 1
    Should Be True  ${notes}[y] + ${notes}[height] <= ${save}[y]
    Should Be True  abs(${save}[y] - ${undo}[y]) < 1
    # text buttons like bibtex and apa, without a border
    FOR  ${button}  IN  save-notes  undo-notes
        Get Style  id=${button}  border-top-style  ==  none
        ${font}=  Get Style  id=show-bibtex  font-size
        Get Style  id=${button}  font-size  ==  ${font}
    END

Notes box is as wide as the other boxes also on a narrow screen
    Add Article With Notes
    Set Viewport Size  360  740
    Open The Notes
    ${details}=  Get BoundingBox  id=details
    ${notes}=  Get BoundingBox  id=notes-text
    Should Be True  abs(${details}[x] - ${notes}[x]) < 2
    Should Be True  abs(${details}[width] - ${notes}[width]) < 2
    ${viewport}=  Get Viewport Size
    Should Be True  ${notes}[x] + ${notes}[width] <= ${viewport}[width]
    [Teardown]  Set Viewport Size  1280  720
