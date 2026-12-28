#!/usr/bin/env ruby
# Render assignment-1-report.md as a printable PDF using the macOS CUPS text filter.

require "cgi"

source_path = ARGV[0] || "assignment-1-report.md"
pdf_path = ARGV[1] || "assignment-1-report-draft.pdf"
lines = File.readlines(source_path, encoding: "UTF-8", chomp: true)
output = []

def plain_inline(text)
  value = text.gsub(/\[([^\]]+)\]\(([^)]+)\)/, '\\1 (\\2)')
  value.gsub(/\*\*([^*]+)\*\*|\*([^*]+)\*|`([^`]+)`/) { Regexp.last_match(1) || Regexp.last_match(2) || Regexp.last_match(3) }
end

def wrap(text, width = 92, indent = "")
  words = text.split(/\s+/)
  rows = []
  current = indent.dup
  words.each do |word|
    if current.length > indent.length && current.length + word.length + 1 > width
      rows << current
      current = indent + word
    else
      current += " " unless current == indent
      current += word
    end
  end
  rows << current unless current == indent
  rows
end

i = 0
while i < lines.length
  line = lines[i]
  if line.start_with?("```")
    output << ""
    i += 1
    while i < lines.length && !lines[i].start_with?("```")
      output.concat(wrap(lines[i], 88, "    "))
      i += 1
    end
    output << ""
  elsif line.match?(/^\s*\|/) && i + 1 < lines.length && lines[i + 1].match?(/^\s*\|?\s*:?-{2,}/)
    rows = []
    i += 2
    while i < lines.length && lines[i].match?(/^\s*\|/)
      rows << lines[i].strip.sub(/^\|/, "").sub(/\|$/, "").split("|").map { |c| plain_inline(c.strip) }
      i += 1
    end
    rows.each do |row|
      output.concat(wrap(row.join("  |  ")))
      output << ""
    end
    next
  elsif line.match?(/^\#{1,6}\s+/)
    title = plain_inline(line.sub(/^\#{1,6}\s+/, ""))
    output << ""
    output.concat(wrap(title.upcase, 88))
    output << ("=" * [title.length, 70].min) if line.start_with?("# ")
    output << ""
  elsif line.strip == "---"
    output << ("-" * 70)
  elsif line.strip.empty?
    output << ""
  else
    clean = plain_inline(line.strip)
    output.concat(wrap(clean))
  end
  i += 1
end

text_path = "#{pdf_path}.txt"
File.write(text_path, output.join("\n") + "\n", encoding: "UTF-8")
pid = Process.spawn("cupsfilter", "-i", "text/plain", "-m", "application/pdf", "-t", "Odometry assignment, combination 20", text_path, out: pdf_path)
_, status = Process.wait2(pid)
abort "PDF rendering failed (#{status.exitstatus})" unless status.success?
File.delete(text_path) if File.exist?(text_path)
puts "Wrote #{pdf_path}"
