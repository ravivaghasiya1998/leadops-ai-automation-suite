function renderInline(text) {
  const parts = text.split(/(`[^`]+`|\*\*[^*]+\*\*)/g).filter(Boolean);

  return parts.map((part, index) => {
    if (part.startsWith("**") && part.endsWith("**")) {
      return <strong key={`${part}-${index}`}>{part.slice(2, -2)}</strong>;
    }

    if (part.startsWith("`") && part.endsWith("`")) {
      return <code key={`${part}-${index}`}>{part.slice(1, -1)}</code>;
    }

    return <span key={`${part}-${index}`}>{part}</span>;
  });
}

function renderBlock(block, index) {
  const lines = block.split("\n").map((line) => line.trimEnd());
  const bulletLines = lines.filter((line) => /^[-*]\s+/.test(line));
  const orderedLines = lines.filter((line) => /^\d+\.\s+/.test(line));

  if (bulletLines.length === lines.length) {
    return (
      <ul key={`block-${index}`} className="markdown-list">
        {lines.map((line) => (
          <li key={line}>{renderInline(line.replace(/^[-*]\s+/, ""))}</li>
        ))}
      </ul>
    );
  }

  if (orderedLines.length === lines.length) {
    return (
      <ol key={`block-${index}`} className="markdown-list">
        {lines.map((line) => (
          <li key={line}>{renderInline(line.replace(/^\d+\.\s+/, ""))}</li>
        ))}
      </ol>
    );
  }

  return (
    <p key={`block-${index}`} className="markdown-paragraph">
      {lines.map((line, lineIndex) => (
        <span key={`${line}-${lineIndex}`}>
          {renderInline(line)}
          {lineIndex < lines.length - 1 ? <br /> : null}
        </span>
      ))}
    </p>
  );
}

export default function MarkdownText({ text }) {
  if (!text) {
    return null;
  }

  const normalized = text.replace(/\r\n/g, "\n").trim();
  const blocks = normalized.split(/\n\s*\n/).filter(Boolean);

  return <div className="markdown-text">{blocks.map((block, index) => renderBlock(block, index))}</div>;
}
