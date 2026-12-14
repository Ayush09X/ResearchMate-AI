import { FileText } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export default function CitationBadge({ citation, onNavigatePage }) {
  const navigate = useNavigate();

  const handleClick = () => {
    if (onNavigatePage) {
      onNavigatePage(citation.page_number, citation.doc_id);
    } else {
      navigate(`/reader/${citation.doc_id}?page=${citation.page_number}`);
    }
  };

  return (
    <button
      type="button"
      onClick={handleClick}
      title={citation.snippet}
      className="inline-flex items-center gap-1.5 rounded-md border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-700 hover:border-blue-300 hover:bg-blue-50 hover:text-blue-800 transition-colors cursor-pointer"
    >
      <FileText className="h-3.5 w-3.5 text-blue-700" />
      <span className="truncate max-w-[160px]">{citation.filename}</span>
      <span className="font-mono text-blue-800"> · Page {citation.page_number} </span>

    </button>
  );
}
