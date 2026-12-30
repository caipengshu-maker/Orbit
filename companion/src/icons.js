const paths={
  moon:'M20.7 14.3A9 9 0 0 1 9.7 3.3a9 9 0 1 0 11 11Z',
  sun:'M17 12a5 5 0 1 0-10 0 5 5 0 0 0 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.4 1.4M17.6 17.6 19 19M5 19l1.4-1.4M17.6 6.4 19 5',
  dock:'M5 17H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v6M8 21h5m-3-4v4 M15 14h7v7h-7zM6 7l5 5m-4 0h4V8',
  settings:'M4 7h8m4 0h4M4 17h3m4 0h9M12 7a2 2 0 1 0 4 0 2 2 0 1 0-4 0M7 17a2 2 0 1 0 4 0 2 2 0 1 0-4 0',
  rotate:'M9 7c-4 .5-7 2.3-7 5s4.3 5 10 5 10-2.2 10-5c0-2.2-2.5-4-6-4.8 M12 14l3 3-3 3',
  reset:'M4 11a8 8 0 1 1 2 6 M4 5v6h6',minus:'M5 12h14',plus:'M5 12h14M12 5v14',play:'M6 4v16l13-8Z',pause:'M8 5v14M16 5v14',
  feather:'M3 21 15 9m-9 9v-6l8-8a4.24 4.24 0 0 1 6 6l-3 3h-5m3 2-3 3H6',
  idle:'M8 4a9 9 0 1 0 8 0M12 3v9', working:'M13 2 4 14h7l-1 8 10-12h-8z',thinking:'M9 18h6M10 21h4M9 15v-1a6.2 6.2 0 1 1 6 0v1',
  tool_running:'M21 5a6 6 0 0 1-7 8l-7 7a2.5 2.5 0 1 1-3-3l7-7a6 6 0 0 1 8-7l-4 4 2 2z',
  waiting_for_input:'M8 18l-5 3V6a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2zM8 9h8m-8 4h5',
  requesting_approval:'M12 2 4 5v6q0 7 8 11 8-4 8-11V5zM9 11l2 2 4-4',success:'M21 12a9 9 0 1 1-9-9q2.6 0 4 1M8 11l4 4 9-10',
  failed:'M12 3 2 20h20zM12 9v4m0 3v.5',offline:'M3 3l18 18M2 8l3-2m4-1q6-2 13 3M5 12q2-2 5-2m5 0q2 0 4 2M8 16q4-3 8 0m-4 3v.5',
  sleep:'M20 14a9 9 0 0 1-11-11 9 9 0 1 0 11 11M15 4h5l-5 5h5',approved:'M4 12l6 6L20 6'
}
export function icon(key){
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg')
  svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true');svg.setAttribute('class','icon')
  const p=document.createElementNS(svg.namespaceURI,'path');p.setAttribute('d',paths[key]);svg.append(p);return svg
}
