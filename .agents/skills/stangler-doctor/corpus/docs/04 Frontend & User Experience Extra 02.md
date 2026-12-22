Source: ARIA Authoring Practices Guide - W3C Web Accessibility Initiative
URL: https://www.w3.org/WAI/ARIA/apg/
document.documentElement.className = document.documentElement.className.replace('no-js', 'has-js'); function downloadJSAtOnload() { var element = document.createElement("script"); element.src = "/WAI/assets/scripts/main.js?1797605545901980233"; document.body.appendChild(element); } window.addEventListener("load", downloadJSAtOnload, false); ARIA Authoring Practices Guide | APG | WAI | W3C
{"@context":"https://schema.org","@type":"WebPage","author":{"@type":"Person","name":"W3C Web Accessibility Initiative (WAI)"},"description":"Accessibility resources free online from the international standards organization: W3C Web Accessibility Initiative (WAI).","headline":"ARIA Authoring Practices Guide","url":"https://www.w3.org/WAI/ARIA/apg/"}
Skip to content
ARIA Authoring Practices Guide (APG)
How to build accessibility semantics into web patterns and widgets
W3C homepage Web Accessibility Initiative (WAI) homepage
APG Home
Patterns
Practices
Index
About
All WCAG 2 Guidance
.nav { background: none; } .nav-related-info { /* blue bar with the "About:" links */ background: #005a9c; color: #fff; } .nav-related-info a { color: #fff !important; } .nav-page-specific { /* light blue bar with page/section specific navigation/pager */ margin-bottom: 1.25em; } .nav a:link, .nav a:visited { color: #036; color: var(--w3c-blue); } .nav a:hover, .nav a:active { color: var(--dk-blue); } .nav-hack.sidebar a:hover, .nav-hack.sidebar a:active { color: var(--dk-blue); text-decoration: underline; } .standalone-resource-about, .standalone-resource-pager { margin: 0; } nav.standalone-resource-about { padding: .5em 0 1.5em 0; font-style: italic; } .nav .standalone-resource-pager ul { align-items: center; } .nav .standalone-resource-pager a, .nav .standalone-resource-pager span { margin-left: 0; margin-right: 1.5em; padding: .5em; } .pager-icon { vertical-align: middle; padding: 0 0 0.15em 0; margin: 0 -0.4em; width: 1.65em; height: 2em; fill: var(--dk-blue) } .category-icon { vertical-align: middle; padding: 0 0.25em 0.25em 0.25em; width: 2em; height: 2em; } .zstandalone-resource-pager { padding: .7em 0; } .standalone-resource-pager zul { display: block; } .standalone-resource-pager zul li { display: inline; } .nav-hack { font-size: .85rem; /*justify-self: end;*/ align-self: start; } .nav-hack ul { list-style: none; border-bottom: 1px solid #BCBCBC; padding-left: 0 } .nav-hack li:not(:first-child){ padding-top: 0.4em; line-height: 1.2; border-top: 1px solid #BCBCBC; } .nav-hack li a { text-decoration: none; } .nav-hack h3 { margin: 0; font-size: 1rem; } .nav-hack p { margin: 0; } h2#sidebar-header { font-size: .95rem; } /* skip link */ .button--skip-link { background-color: var(--gold) !important; border-color: var(--gold) !important; outline-color: currentColor !important; color: var(--off-black) !important; font-weight: 600; font-size: larger; margin: 0 auto; position: absolute; z-index: 20; left: 0; right: 0; top: 0.5em; width: 10em; opacity: 1; transition: transform 0.1875s ease-out, opacity 0.1875s ease-out; } .button--skip-link:not(:focus):not(:hover) { transform: translateY(-4em); opacity: 0; } .standalone-resource-navrule { border:none; border-top: 1px solid grey } .standalone-resource-about ul, .standalone-resource-pager ul { list-style: none; } .standalone-resource-about a, .standalone-resource-pager a, .standalone-resource-about span, .standalone-resource-pager span { margin-left:.8em; margin-right:.8em; } .minimal-header-name a { text-decoration: none; } .minimal-header-name a:hover, .minimal-header-name a:focus { text-decoration: underline; }
ARIA Authoring Practices Guide
ARIA Authoring Practices Guide
const parentPage = window.location.pathname.match( //(patterns|practices|about)// )?.[1]; if (parentPage) { const parentHref = 'a[href*="' + parentPage + '"]'; document.querySelector(parentHref).classList.add('active'); }
ARIA Authoring Practices Guide (APG) Home
Learn to use the accessibility semantics defined by the Accessible Rich Internet Application (ARIA) specification to create accessible web experiences. This guide describes how to apply accessibility semantics to common design patterns and widgets. It provides design patterns and functional examples complemented by in-depth guidance for fundamental practices.
View Patterns
APG Resources
Building blocks that help you make the web accessible
Design Patterns and Examples
Learn how to make accessible web components and widgets with ARIA roles, states and properties and by implementing keyboard support. One or more ways of implementing each pattern is demonstrated with a functional example.
Learn More
Use ARIA Landmarks
Learn how to use HTML sectioning elements and ARIA landmark roles to make it easy for assistive technology users to understand the meaning of the layout of a page.
Learn More
Providing Accessible Names and Descriptions
Providing elements with accessible names and, where appropriate, accessible descriptions is one of the most important responsibilities authors have when developing accessible web experiences.
Learn More
And So Much More...
Learn about other fundamental practices related to correctly using accessibility semantics, developing keyboard interfaces, and more.
Learn More
Get Involved
The APG Task Force relies on broad community representation and participation to continuously improve the usefulness and quality of the APG. There are a variety of ways you can get involved and help promote development of accessible experiences.
Join the Task Force
To join the APG Task Force, individuals need to first join the W3C ARIA Working Group. Participants are expected to actively contribute to the work of the task force.
Learn more about the work of the task force and how to join
Contribute via GitHub
Many valuable contributions are made by people who find or raise issues of interest in our GitHub repository and then submit proposed changes via a GitHub pull request. If you choose this path, please start by studying our guidelines for contributing to the repository and maintaining code quality.
View ReadMe in the GitHub repository
Mailing Lists
The APG Task Force uses the public aria-practices mailing list for email discussion. Meeting announcements, agendas, and links to minutes are sent to the mailing list. While GitHub issues are the preferred place to discuss APG content, the mailing list is available to anyone who would prefer to communicate with the APG Task Force via email.
View the aria-practices mailing list archive
Help improve this page
Please share your ideas, suggestions, or comments via e-mail to the publicly-archived list public-aria-practices@w3.org or via GitHub.
E-mailFork & Edit on GitHubNew GitHub Issue
Back to Top
W3C Web Accessibility Initiative (WAI)
Strategies, standards, resources to make the Web accessible to people with disabilities
Get News in Email
LinkedIn
Mastodon
YouTube
Home
Contact
Site map
Support WAI
News
Accessibility statement
All Translations
Resources for roles
Copyright © 2026 World Wide Web Consortium.
W3C® liability, trademark and permissive license rules apply unless otherwise noted. See Permission to Use WAI Material.
svg4everybody(); var translationStrings = {};
--------------------------------------------------------------------------------

--------------------------------------------------------------------------------
Source: ARIA Authoring Practices Guide: Practices - W3C Web Accessibility Initiative
URL: https://www.w3.org/WAI/ARIA/apg/practices/
document.documentElement.className = document.documentElement.className.replace('no-js', 'has-js'); function downloadJSAtOnload() { var element = document.createElement("script"); element.src = "/WAI/assets/scripts/main.js?1797605545901980233"; document.body.appendChild(element); } window.addEventListener("load", downloadJSAtOnload, false); Practices | APG | WAI | W3C
{"@context":"https://schema.org","@type":"WebPage","author":{"@type":"Person","name":"W3C Web Accessibility Initiative (WAI)"},"description":"Accessibility resources free online from the international standards organization: W3C Web Accessibility Initiative (WAI).","headline":"Practices","url":"https://www.w3.org/WAI/ARIA/apg/practices/"}
Skip to content
ARIA Authoring Practices Guide (APG)
How to build accessibility semantics into web patterns and widgets
W3C homepage Web Accessibility Initiative (WAI) homepage
APG Home
Patterns
Practices
Index
About
All WCAG 2 Guidance
.nav { background: none; } .nav-related-info { /* blue bar with the "About:" links */ background: #005a9c; color: #fff; } .nav-related-info a { color: #fff !important; } .nav-page-specific { /* light blue bar with page/section specific navigation/pager */ margin-bottom: 1.25em; } .nav a:link, .nav a:visited { color: #036; color: var(--w3c-blue); } .nav a:hover, .nav a:active { color: var(--dk-blue); } .nav-hack.sidebar a:hover, .nav-hack.sidebar a:active { color: var(--dk-blue); text-decoration: underline; } .standalone-resource-about, .standalone-resource-pager { margin: 0; } nav.standalone-resource-about { padding: .5em 0 1.5em 0; font-style: italic; } .nav .standalone-resource-pager ul { align-items: center; } .nav .standalone-resource-pager a, .nav .standalone-resource-pager span { margin-left: 0; margin-right: 1.5em; padding: .5em; } .pager-icon { vertical-align: middle; padding: 0 0 0.15em 0; margin: 0 -0.4em; width: 1.65em; height: 2em; fill: var(--dk-blue) } .category-icon { vertical-align: middle; padding: 0 0.25em 0.25em 0.25em; width: 2em; height: 2em; } .zstandalone-resource-pager { padding: .7em 0; } .standalone-resource-pager zul { display: block; } .standalone-resource-pager zul li { display: inline; } .nav-hack { font-size: .85rem; /*justify-self: end;*/ align-self: start; } .nav-hack ul { list-style: none; border-bottom: 1px solid #BCBCBC; padding-left: 0 } .nav-hack li:not(:first-child){ padding-top: 0.4em; line-height: 1.2; border-top: 1px solid #BCBCBC; } .nav-hack li a { text-decoration: none; } .nav-hack h3 { margin: 0; font-size: 1rem; } .nav-hack p { margin: 0; } h2#sidebar-header { font-size: .95rem; } /* skip link */ .button--skip-link { background-color: var(--gold) !important; border-color: var(--gold) !important; outline-color: currentColor !important; color: var(--off-black) !important; font-weight: 600; font-size: larger; margin: 0 auto; position: absolute; z-index: 20; left: 0; right: 0; top: 0.5em; width: 10em; opacity: 1; transition: transform 0.1875s ease-out, opacity 0.1875s ease-out; } .button--skip-link:not(:focus):not(:hover) { transform: translateY(-4em); opacity: 0; } .standalone-resource-navrule { border:none; border-top: 1px solid grey } .standalone-resource-about ul, .standalone-resource-pager ul { list-style: none; } .standalone-resource-about a, .standalone-resource-pager a, .standalone-resource-about span, .standalone-resource-pager span { margin-left:.8em; margin-right:.8em; } .minimal-header-name a { text-decoration: none; } .minimal-header-name a:hover, .minimal-header-name a:focus { text-decoration: underline; }
Practices
Practices
const parentPage = window.location.pathname.match( //(patterns|practices|about)// )?.[1]; if (parentPage) { const parentHref = 'a[href*="' + parentPage + '"]'; document.querySelector(parentHref).classList.add('active'); }
## Landmark Regions
ARIA landmark roles provide a powerful way to identify the organization and structure of a web page.
## Providing Accessible Names and Descriptions
Providing elements with accessible names, and where appropriate, accessible descriptions, is one of the most important responsibilities authors have when developing accessible web experiences.
## Developing a Keyboard Interface
Unlike native HTML form elements, browsers do not provide keyboard support for graphical user interface (GUI) components that are made accessible with ARIA; authors have to provide the keyboard support in their code.
## Grid and Table Properties
To fully present and describe a grid or table, in addition to parsing the headers, rows, and cells using the roles described in the grid pattern or table pattern, assistive technologies need to be able to determine other structural and presentation characteristics, such as the number and visibility of rows and columns.
## Communicating Value and Limits for Range Widgets
ARIA defines the following roles as range widgets, which means they communicate a value that is typically numeric and constrained to defined limits.
## Structural Roles
ARIA provides a set of roles that convey the accessibility semantics of structures on a page.
## Hiding Semantics with the presentation Role
While ARIA is primarily used to express semantics, there are some situations where hiding an element’s semantics from assistive technologies is helpful.
Help improve this page
Please share your ideas, suggestions, or comments via e-mail to the publicly-archived list public-aria-practices@w3.org or via GitHub.
E-mailFork & Edit on GitHubNew GitHub Issue
Back to Top
W3C Web Accessibility Initiative (WAI)
Strategies, standards, resources to make the Web accessible to people with disabilities
Get News in Email
LinkedIn
Mastodon
YouTube
Home
Contact
Site map
Support WAI
News
Accessibility statement
All Translations
Resources for roles
Copyright © 2026 World Wide Web Consortium.
W3C® liability, trademark and permissive license rules apply unless otherwise noted. See Permission to Use WAI Material.
svg4everybody(); var translationStrings = {};