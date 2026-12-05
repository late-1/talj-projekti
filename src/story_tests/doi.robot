*** Settings ***
Documentation  US#75 DOI lookup: the user can fill in the details of a reference with its DOI or a link.
...  Acceptance criteria:
...  1. The add reference page has a field for a DOI or link on top, below the heading, and the button autofill next to it.
...  2. autofill fetches the details of the DOI and fills in the type of the reference and its fields; the user checks them and adds the reference as before. Nothing is added by autofill.
...  3. The DOI can be given as such or as a doi.org or ACM link, and Enter in the DOI field works like autofill.
...  4. autofill replaces the type and the fields; the key, tags, notes and the DOI or link stay.
...  5. An unknown DOI, text that is not a DOI and a failed fetch are told to the user, and the form stays as it was.
...  6. The DOI field is among the other fields of the types that have it, and autofill puts the DOI alone there also from a link. The DOI or link on top is not saved.
...
...  The tests read the details from src/tests/doi_fixtures instead of doi.org (unit tests: doi_test.py).
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Application And Open Add Page

*** Variables ***
${ARTICLE_DOI}   10.1145/361598.361623
${CHAPTER_DOI}   10.1007/978-3-540-24853-8_4
${PARNAS}        On the criteria to be used in decomposing systems into modules

*** Keywords ***
Reset Application And Open Add Page
    Reset Application
    Submit Registration  maija  ${PASSWORD}  ${PASSWORD}
    Go To  ${HOME_URL}/add

Autofill
    [Arguments]  ${doi}
    Fill Text  id=doi_query  ${doi}
    Click  id=autofill

Article Should Be Filled In
    Get Text  .flash  ==  Details filled in from the DOI. Check them before adding.
    Get Checkbox State  id=type-article  ==  checked
    Get Text  id=doi  ==  ${ARTICLE_DOI}
    Get Text  id=author  ==  Parnas, D. L.
    Get Text  id=title  ==  ${PARNAS}
    Get Text  id=journal  ==  Communications of the ACM
    Get Text  id=year  ==  1972
    Get Text  id=volume  ==  15
    Get Text  id=number  ==  12
    Get Text  id=pages  ==  1053-1058

*** Test Cases ***
DOI or link field and autofill are on top of the add form
    Get Text  label[for="doi_query"]  ==  DOI or link
    Get Text  id=autofill  ==  autofill
    Get Text  .doi-query-field  *=  For example 10.1145/2380552.2380613 or a doi.org or ACM link.
    ${heading}=  Get BoundingBox  h1
    ${doi}=  Get BoundingBox  id=doi_query
    ${autofill}=  Get BoundingBox  id=autofill
    ${types}=  Get BoundingBox  .type-choice
    Should Be True  ${heading}[y] + ${heading}[height] <= ${doi}[y]
    Should Be True  ${doi}[y] + ${doi}[height] <= ${types}[y]
    # the button is on the same row, right of the field
    Should Be True  ${doi}[x] + ${doi}[width] < ${autofill}[x]
    Should Be True  abs((${doi}[y] + ${doi}[height] / 2) - (${autofill}[y] + ${autofill}[height] / 2)) < 4
    # the DOI field of the reference is among the other fields
    ${pages}=  Get BoundingBox  id=pages
    ${doi_field}=  Get BoundingBox  id=doi
    Should Be True  ${pages}[y] + ${pages}[height] <= ${doi_field}[y]
    Get Text  label[for="doi"]  ==  DOI (optional)

Autofill fills in the type and the fields of an article
    Click  label[for="type-book"]
    Autofill  https://dl.acm.org/doi/${ARTICLE_DOI}
    Article Should Be Filled In
    Get Text  id=doi_query  ==  https://dl.acm.org/doi/${ARTICLE_DOI}
    Get Element States  id=publisher  contains  hidden

Autofill chooses a type of the more menu
    Autofill  ${CHAPTER_DOI}
    Get Checkbox State  id=type-incollection  ==  checked
    Get Text  .type-more-label  ==  incollection
    Get Text  id=title  ==  Generative Acceptance Testing for Difficult-to-Test Software
    Get Text  id=booktitle  ==  Lecture Notes in Computer Science
    Get Text  id=publisher  ==  Springer Berlin Heidelberg
    Get Text  id=address  ==  Berlin, Heidelberg

Enter in the DOI field works like autofill
    Fill Text  id=doi_query  doi:${ARTICLE_DOI}
    Press Keys  id=doi_query  Enter
    Article Should Be Filled In

Filled in reference is added with Enter in a field
    Autofill  ${ARTICLE_DOI}
    Get Text  id=title  ==  ${PARNAS}
    Press Keys  id=title  Enter
    Get Text  .flash  ==  Reference added with the key parnas1972
    Go To  ${HOME_URL}/references
    Click  .reference-card >> nth=0
    Get Text  id=bibtex  *=  @article{parnas1972,
    Get Text  id=bibtex  *=  doi     = {${ARTICLE_DOI}}

Autofill adds nothing
    Autofill  ${ARTICLE_DOI}
    Get Text  .flash  *=  Details filled in
    Go To  ${HOME_URL}/references
    Get Element Count  .reference-card  ==  0

Autofill replaces the fields but keeps the key, tags and notes
    Fill Text  id=title  Old title
    Fill Text  id=volume  99
    Fill Text  id=cite_key  parnas
    Fill Text  id=notes  Read this
    Autofill  ${ARTICLE_DOI}
    Get Text  id=title  ==  ${PARNAS}
    Get Text  id=volume  ==  15
    Get Text  id=cite_key  ==  parnas
    Get Text  id=notes  ==  Read this

Unknown DOI is told and the form stays as it was
    Click  label[for="type-book"]
    Fill Text  id=title  Refactoring
    Autofill  10.1234/not-found
    Get Text  .flash  ==  No reference found with the DOI 10.1234/not-found
    Get Checkbox State  id=type-book  ==  checked
    Get Text  id=title  ==  Refactoring
    Get Text  id=doi_query  ==  10.1234/not-found

Text that is not a DOI is told
    Autofill  clean code
    Get Text  .flash  ==  Not a DOI: clean code

Failed fetch is told
    Autofill  10.0000/unreachable
    Get Text  .flash  ==  Could not fetch the details. Try again later or fill them in.

Book from a DOI has no DOI field
    Fill Text  id=doi  10.9999/old
    Autofill  https://doi.org/10.1007/978-1-4842-0076-6
    Get Checkbox State  id=type-book  ==  checked
    Get Text  id=title  ==  Pro Git
    Get Element States  id=doi  contains  hidden
    Click  label[for="type-article"]
    Get Text  id=doi  ==  ${EMPTY}

DOI field and autofill fit on a narrow screen
    Set Viewport Size  360  740
    Go To  ${HOME_URL}/add
    ${autofill}=  Get BoundingBox  id=autofill
    ${doi}=  Get BoundingBox  id=doi_query
    ${viewport}=  Get Viewport Size
    Should Be True  ${autofill}[x] + ${autofill}[width] <= ${viewport}[width]
    Should Be True  ${doi}[x] + ${doi}[width] < ${autofill}[x]
    [Teardown]  Set Viewport Size  1280  720
