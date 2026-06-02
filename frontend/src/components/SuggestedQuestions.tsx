/**
 * SuggestedQuestions component - Quick prompt buttons for common queries.
 */

interface SuggestedQuestionsProps {
  onSelect: (question: string) => void;
  disabled?: boolean;
}

const SUGGESTED_QUESTIONS = [
  'Why did Video A perform better than Video B?',
  'Compare engagement rates.',
  'Compare the first 5 seconds hook.',
  'Suggest improvements for Video B.',
  'Which creator has better audience engagement?',
  'Compare content structure.',
  'Analyze the call-to-action in both videos.',
  'What keywords and topics do they cover?',
];

export default function SuggestedQuestions({ onSelect, disabled }: SuggestedQuestionsProps) {
  return (
    <div className="suggested-questions glass-card" id="suggested-questions">
      <div className="suggested-questions-title">
        Quick Prompts
      </div>
      {SUGGESTED_QUESTIONS.map((question, idx) => (
        <button
          key={idx}
          className="suggested-btn"
          onClick={() => onSelect(question)}
          disabled={disabled}
          id={`suggested-q-${idx}`}
        >
          {question}
        </button>
      ))}
    </div>
  );
}
