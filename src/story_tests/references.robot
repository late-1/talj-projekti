*** Settings ***
Documentation  US#1, US#2 and US#19: the references are listed and each opens its own page with the BibTeX and the citation.
...  US#50: the details are in the topmost box of the reference page; the other criteria of US#50 are in notes.robot.
...
...  US#94 Citation styles: the user sees the reference in five citation styles and can copy them.
...  Acceptance criteria:
...  1. The cite button of the reference page opens a box with the reference in the styles APA, Chicago, Harvard, IEEE and MLA, one below the other in alphabetical order.
...  2. The name of each style is above its citation, small and grey, with a clearly wider space above it than below it. A thin line from side to side of the box separates the styles.
...  3. The names of journals and books are in italics.
...  4. The authors are written as each style wants (APA with initials), with the limits of each style for the number of authors (unit tests).
...  5. Every reference type is written in every style (unit tests).
...  6. copy at the right side on the line of the name copies the citation to the clipboard and shows copied for a moment.
Resource  resource.robot
Library   Collections
Suite Setup      Open Browser With Clipboard
Suite Teardown   Close Browser
Test Setup       Reset Application And Register

*** Keywords ***
Open Browser With Clipboard
    Open And Configure Browser
    # the copy button needs a permission to use the clipboard
    @{permissions}=  Create List  clipboard-read  clipboard-write
    New Context  permissions=${permissions}
    New Page  about:blank

Reset Application And Register
    Reset Application
    Submit Registration  maija  ${PASSWORD}  ${PASSWORD}

Buttons Should Be Above The Details And Within Their Sides
    # the box of the fields is the topmost box
    ${bibtex}=  Get BoundingBox  id=details
    FOR  ${button}  IN  back  copy  edit  delete
        ${box}=  Get BoundingBox  id=${button}
        Should Be True  ${box}[y] + ${box}[height] <= ${bibtex}[y]
        Should Be True  ${box}[x] >= ${bibtex}[x] - 1
        Should Be True  ${box}[x] + ${box}[width] <= ${bibtex}[x] + ${bibtex}[width] + 1
    END
    ${back}=  Get BoundingBox  id=back
    ${delete}=  Get BoundingBox  id=delete
    # back is at the left side and delete at the right side of the box
    Should Be True  abs(${back}[x] - ${bibtex}[x]) < 2
    Should Be True  abs(${delete}[x] + ${delete}[width] - ${bibtex}[x] - ${bibtex}[width]) < 2

Add Article
    [Arguments]  ${title}=Clean Code  ${author}=Martin, Robert  ${year}=2008
    Go To  ${HOME_URL}/add
    Fill Text  id=author  ${author}
    Fill Text  id=title  ${title}
    Fill Text  id=journal  Journal of Software
    Fill Text  id=year  ${year}
    Fill Text  id=pages  12-34
    Click  input[type="submit"]
    Get Text  .flash  *=  Reference added

Open List
    Click  .nav-left >> text=view
    Get Url  ==  ${HOME_URL}/references

*** Test Cases ***
List is empty at first
    Open List
    Get Text  main  *=  No references yet
    Get Element Count  .reference-card  ==  0

Added references are listed newest first
    Add Article  title=Clean Code
    Add Article  title=Clean Architecture  year=2017
    Open List
    Get Element Count  .reference-card  ==  2
    Get Text  .reference-card >> nth=0  *=  Clean Architecture
    Get Text  .reference-card >> nth=0  *=  Martin, Robert (2017)
    Get Text  .reference-card >> nth=0  *=  Journal of Software
    Get Text  .reference-card >> nth=1  *=  Clean Code

Each reference is in a box with a thin border
    Add Article
    Open List
    Get Style  .reference-card  border-top-width  ==  1px
    Get Style  .reference-card  border-top-style  ==  solid

Clicking a box opens the BibTeX page
    Add Article
    Open List
    Click  .reference-card
    Get Url  matches  ${HOME_URL}/references/\\d+\\?back=.*
    Get Text  id=bibtex  *=  @article{martin2008,
    Get Text  id=bibtex  *=  title${SPACE*3}= {Clean Code}
    Get Text  id=bibtex  *=  pages${SPACE*3}= {12--34}
    Get Text  .nav-left a.active  ==  view

Copy button copies the BibTeX to the clipboard
    Add Article
    Open List
    Click  .reference-card
    ${bibtex}=  Get Text  id=bibtex
    Click  id=copy
    Get Text  id=copy  ==  copied
    ${clipboard}=  Evaluate JavaScript  ${None}  () => navigator.clipboard.readText()
    Should Be Equal  ${clipboard}  ${bibtex}
    Should Start With  ${clipboard}  @article{martin2008,
    Should End With  ${clipboard}  }

Buttons are above the details and within their sides
    Add Article
    Open List
    Click  .reference-card
    Buttons Should Be Above The Details And Within Their Sides

Copy, edit and delete are in a row on the right in this order
    Add Article
    Open List
    Click  .reference-card
    ${copy}=  Get BoundingBox  id=copy
    ${edit}=  Get BoundingBox  id=edit
    ${delete}=  Get BoundingBox  id=delete
    Should Be True  abs(${copy}[y] - ${edit}[y]) < 2
    Should Be True  abs(${copy}[y] - ${delete}[y]) < 2
    Should Be True  ${copy}[x] + ${copy}[width] <= ${edit}[x]
    Should Be True  ${edit}[x] + ${edit}[width] <= ${delete}[x]

Buttons stay within the sides of the details on a narrow screen
    Add Article
    Open List
    Click  .reference-card
    Set Viewport Size  360  740
    Buttons Should Be Above The Details And Within Their Sides
    ${viewport}=  Get Viewport Size
    Click  id=show-citation
    FOR  ${box}  IN  citation  details
        ${bounds}=  Get BoundingBox  id=${box}
        Should Be True  ${bounds}[x] + ${bounds}[width] <= ${viewport}[width]
    END
    [Teardown]  Set Viewport Size  1280  720

Fields are in the topmost box and the other boxes open below the buttons
    Add Article
    Open List
    Click  .reference-card
    ${details}=  Get BoundingBox  id=details
    ${toggle}=  Get BoundingBox  id=show-bibtex
    Should Be True  ${details}[y] + ${details}[height] <= ${toggle}[y]
    # the notes box is the text field of the notes form
    FOR  ${box}  ${shown}  IN  bibtex  bibtex  citation  citation  notes-box  notes-text
        Get Element States  id=${shown}  contains  hidden
    END
    FOR  ${box}  ${shown}  IN  bibtex  bibtex  citation  citation  notes-box  notes-text
        Click  [data-box="${box}"]
        ${bounds}=  Get BoundingBox  id=${shown}
        Should Be True  ${toggle}[y] + ${toggle}[height] <= ${bounds}[y]
        Should Be True  abs(${details}[x] - ${bounds}[x]) < 2
        Should Be True  abs(${details}[width] - ${bounds}[width]) < 2
        Get Style  id=${shown}  border-top-style  ==  solid
        Get Style  id=${shown}  border-top-width  ==  1px
    END

Details show the citation and every filled field
    Add Article
    Open List
    Click  .reference-card
    Click  id=show-citation
    Get Text  id=citation-apa  ==  Martin, R. (2008). Clean Code. Journal of Software, 12–34.
    Get Style  id=citation-apa >> i  font-style  ==  italic
    Get Text  id=data-type  ==  article
    Get Text  id=data-key  ==  martin2008
    Get Text  id=data-author  ==  Martin, Robert
    Get Text  id=data-title  ==  Clean Code
    Get Text  id=data-journal  ==  Journal of Software
    Get Text  id=data-year  ==  2008
    Get Text  id=data-pages  ==  12-34
    Get Element Count  id=data-volume  ==  0

Back button returns to the list
    Add Article
    Open List
    Click  .reference-card
    Click  id=back
    Get Url  ==  ${HOME_URL}/references
    Get Element Count  .reference-card  ==  1

User sees only own references
    Add Article  title=Secret of Maija
    Open List
    Click  .reference-card
    ${url}=  Get Url
    Click  text=log out
    Submit Registration  uolevi  ${PASSWORD}  ${PASSWORD}
    Open List
    Get Element Count  .reference-card  ==  0
    Go To  ${url}
    Get Text  body  not contains  Secret of Maija
    Get Element Count  id=bibtex  ==  0

Cite shows every style below each other with its name above it
    Add Article  author=Martin, Robert C. and Fowler, Martin
    Open List
    Click  .reference-card
    Get Text  id=show-citation  ==  cite
    Click  id=show-citation
    ${names}=  Get Elements  .citation-style
    ${texts}=  Create List
    FOR  ${name}  IN  @{names}
        ${text}=  Get Text  ${name}
        Append To List  ${texts}  ${text}
    END
    ${expected}=  Create List  APA  Chicago  Harvard  IEEE  MLA
    Lists Should Be Equal  ${texts}  ${expected}
    Get Text  id=citation-chicago  ==  Martin, Robert C., and Martin Fowler. “Clean Code.” Journal of Software (2008): 12–34.
    Get Text  id=citation-ieee  ==  R. C. Martin and M. Fowler, “Clean Code,” Journal of Software, pp. 12–34, 2008.
    FOR  ${style}  IN  apa  chicago  harvard  ieee  mla
        Get Style  id=citation-${style} >> i  font-style  ==  italic
    END
    # each name is just above its citation, with much more space above the name
    ${places}=  Evaluate JavaScript  .citations
    ...  (list) => Array.from(list.querySelectorAll("dt")).map((name) => {
    ...  const above = name.previousElementSibling; const below = name.nextElementSibling;
    ...  const rect = name.getBoundingClientRect();
    ...  return {above: above ? rect.top - above.getBoundingClientRect().bottom : -1,
    ...  below: below.getBoundingClientRect().top - rect.bottom}; })
    FOR  ${place}  IN  @{places}
        Should Be True  0 <= ${place}[below] <= 8
        IF  ${place}[above] >= 0
            Should Be True  ${place}[above] >= 3 * ${place}[below] and ${place}[above] >= 20
        END
    END
    # the name is smaller than the citation and grey like the labels of the fields
    ${name}=  Get Style  .citation-style >> nth=0  font-size
    ${text}=  Get Style  id=citation-apa  font-size
    Should Be True  float("${name}"[:-2]) < float("${text}"[:-2])
    ${grey}=  Get Style  id=details >> dt >> nth=0  color
    Get Style  .citations dt >> nth=0  color  ==  ${grey}

Copy next to the name of a style copies its citation
    Add Article
    Open List
    Click  .reference-card
    Click  id=show-citation
    # copy is on the line of the name, on its right
    ${name}=  Get BoundingBox  .citation-style >> nth=3
    ${copy}=  Get BoundingBox  id=copy-ieee
    Should Be True  ${name}[x] + ${name}[width] < ${copy}[x]
    Should Be True  abs((${name}[y] + ${name}[height]) - (${copy}[y] + ${copy}[height])) < 3
    Click  id=copy-ieee
    Get Text  id=copy-ieee  ==  copied
    ${clipboard}=  Evaluate JavaScript  ${None}  () => navigator.clipboard.readText()
    Should Be Equal  ${clipboard}  R. Martin, “Clean Code,” Journal of Software, pp. 12–34, 2008.
    Click  id=copy-mla
    # the text is in the clipboard when copied is shown
    Get Text  id=copy-mla  ==  copied
    ${clipboard}=  Evaluate JavaScript  ${None}  () => navigator.clipboard.readText()
    Should Be Equal  ${clipboard}  Martin, Robert. “Clean Code.” Journal of Software, 2008, pp. 12–34.
    # copy bibtex still copies the BibTeX
    Click  id=copy
    Get Text  id=copy  ==  copied
    ${clipboard}=  Evaluate JavaScript  ${None}  () => navigator.clipboard.readText()
    Should Start With  ${clipboard}  @article{martin2008,
