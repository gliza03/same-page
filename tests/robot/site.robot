*** Settings ***
Documentation       What a visitor should see when the two pages agree, and when they do not.
Library             Browser
Library             SiteLibrary.py
Suite Setup         Start Browser
Test Teardown       Close Page And Stop Site

*** Variables ***
${CHROME}           ${None}
${ISSUE}            css=article.issue

*** Test Cases ***
Pages That Agree Show No Mismatch
    Open Sample Site
    Get Element Count    ${ISSUE}    ==    0
    Statistic Should Be    pairs with no mismatch found    1

An Outdated Edition Date Is Shown Side By Side
    Open Sample Site    edition=07/22/24
    Get Element Count    ${ISSUE}    ==    1
    Get Text    ${ISSUE} >> css=.en mark    ==    01/20/25
    Get Text    ${ISSUE} >> css=.es mark    ==    07/22/24

A Wrong Fee Is Caught
    Open Sample Site    fee=$60
    Get Text    ${ISSUE} >> css=.es mark    ==    $60

A Wrong Deadline Is Caught
    Open Sample Site    days=90
    Get Text    ${ISSUE} >> css=.es mark    ==    90 días

A Day First Date Is Explained
    Open Sample Site    edition=20/01/25
    Get Text    ${ISSUE} >> css=header    contains    writes the day first

A Missing Fact Is Shown Next To The Matching Paragraph
    Open Sample Site    days=treinta
    Get Text    ${ISSUE} >> css=.en mark    ==    30 days
    Get Text    ${ISSUE} >> css=.es blockquote    contains    treinta días

A Visitor Can Filter By Type
    Open Sample Site    edition=20/01/25    fee=$60
    Get Element Count    ${ISSUE}    ==    2
    Click    css=#filters button[data-type="date_format"]
    Get Element Count    ${ISSUE}    ==    1

A Visitor Can Read The Site In Spanish
    Open Sample Site    fee=$60
    Click    css=#language
    Get Text    css=h1    ==    ¿Dice lo mismo la página en español?
    Get Attribute    css=html    lang    ==    es
    Get Text    ${ISSUE} >> css=h3    ==    I-000, Formulario de Ejemplo

The Page Fits On A Phone
    Open Sample Site    fee=$60
    Set Viewport Size    375    800
    ${overflow}=    Evaluate JavaScript    ${None}
    ...    () => document.documentElement.scrollWidth - window.innerWidth
    Should Be True    ${overflow} <= 0

The Published Site Loads Its Real Results
    ${url}=    Start Published Site
    New Page    ${url}
    Wait For Elements State    css=#pages tr >> nth=1    visible
    ${pages}=    Get Element Count    css=#pages tr
    Should Be True    ${pages} > 1

*** Keywords ***
Start Browser
    New Browser    chromium    headless=True    executablePath=${CHROME}
    New Context    viewport={'width': 1280, 'height': 900}

Open Sample Site
    [Arguments]    &{spanish_changes}
    ${url}=    Start Sample Site    &{spanish_changes}
    New Page    ${url}
    Wait For Elements State    css=#stats dd >> nth=0    visible

Statistic Should Be
    [Arguments]    ${label}    ${value}
    Get Text    css=#stats div:has(dt:text-is("${label}")) dd    ==    ${value}

Close Page And Stop Site
    Close Page
    Stop Site
