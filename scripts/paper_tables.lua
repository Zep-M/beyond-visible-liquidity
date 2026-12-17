-- Keep wide tables legible in the PDF without changing their source content.
function Table(t)
  local n = #t.colspecs
  local name = pandoc.utils.stringify(t.head.rows[1].cells[1].contents)
  local w = nil
  if name == 'Comparison' then w = {.35,.14,.12,.10,.14,.15}
  elseif name == 'Population / component' then w = {.32,.16,.13,.10,.13,.16}
  elseif name == 'Queue-witness policy' then w = {.34,.13,.10,.13,.15,.15}
  elseif name == 'Metric' and n == 3 then w = {.60,.20,.20}
  elseif name == 'Item' and n == 2 then w = {.44,.56}
  elseif name == 'Block' then w = {.15,.19,.075,.19,.19,.205}
  elseif name == 'Code' then w = {.075,.27,.19,.20,.265}
  elseif name == 'Date' and n == 7 then w = {.16,.10,.17,.14,.13,.15,.15}
  elseif name == 'Step' then w = {.55,.20,.25}
  end
  if w and #w == n then
    for i=1,n do t.colspecs[i][2]=w[i]*.95 end
  end
  if FORMAT:match('latex') then
    return {pandoc.RawBlock('latex','\\begingroup\\small'),t,pandoc.RawBlock('latex','\\endgroup')}
  end
  return t
end
