import { useState } from 'react';

/**
 * BookCard — Displays a single book with glassmorphism styling.
 */
export default function BookCard({ book }) {
  const [expanded, setExpanded] = useState(false);

  // Generate star rating visual
  const renderStars = (rating) => {
    const stars = [];
    const fullStars = Math.floor(rating);
    for (let i = 0; i < 5; i++) {
      stars.push(
        <svg
          key={i}
          xmlns="http://www.w3.org/2000/svg"
          className={`h-4 w-4 ${i < fullStars ? 'text-brand-orange' : 'text-surface-border-light'}`}
          fill="currentColor"
          viewBox="0 0 20 20"
        >
          <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
        </svg>
      );
    }
    return stars;
  };

  // Gradient placeholder when no image
  const gradients = [
    'from-orange-600/40 to-rose-600/30',
    'from-violet-600/40 to-indigo-600/30',
    'from-emerald-600/40 to-teal-600/30',
    'from-amber-600/40 to-orange-600/30',
    'from-cyan-600/40 to-blue-600/30',
  ];
  const gradient = gradients[(book.id || 0) % gradients.length];

  return (
    <div className="glass-card-hover group animate-fade-in flex flex-col overflow-hidden" id={`book-card-${book.id}`}>
      {/* Image / Placeholder */}
      <div className="relative h-48 overflow-hidden">
        {book.image_url ? (
          <img
            src={book.image_url}
            alt={book.title}
            className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-110"
            loading="lazy"
          />
        ) : (
          <div className={`w-full h-full bg-gradient-to-br ${gradient} flex items-center justify-center`}>
            <svg xmlns="http://www.w3.org/2000/svg" className="h-16 w-16 text-white/20" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
            </svg>
          </div>
        )}
        {/* Price tag */}
        <div className="absolute top-3 right-3 bg-surface-dark/80 backdrop-blur-sm text-brand-orange font-bold text-sm px-3 py-1 rounded-full border border-brand-orange/20">
          £{parseFloat(book.price).toFixed(2)}
        </div>
      </div>

      {/* Content */}
      <div className="p-5 flex flex-col flex-grow">
        {/* Genre badge */}
        {book.ai_genre && book.ai_genre !== 'Unknown' && (
          <span className="badge-orange mb-2 self-start">{book.ai_genre}</span>
        )}

        {/* Title */}
        <h3 className="text-base font-semibold text-text-primary line-clamp-2 mb-1 group-hover:text-brand-orange transition-colors duration-200">
          {book.title}
        </h3>

        {/* Author */}
        {book.author && (
          <p className="text-xs text-text-muted mb-2">by {book.author}</p>
        )}

        {/* Stars */}
        <div className="flex items-center gap-0.5 mb-3">
          {renderStars(book.rating)}
          <span className="ml-2 text-xs text-text-secondary">{book.rating}</span>
        </div>

        {/* AI Summary */}
        {book.ai_summary && (
          <div className="mt-auto">
            <p className={`text-sm text-text-secondary leading-relaxed ${expanded ? '' : 'line-clamp-3'}`}>
              {book.ai_summary}
            </p>
            {book.ai_summary.length > 120 && (
              <button
                onClick={() => setExpanded(!expanded)}
                className="text-xs text-brand-orange hover:text-brand-orange-light mt-1 transition-colors"
              >
                {expanded ? 'Show less' : 'Read more'}
              </button>
            )}
          </div>
        )}

        {/* Description fallback */}
        {!book.ai_summary && book.description && (
          <div className="mt-auto">
            <p className={`text-sm text-text-secondary leading-relaxed ${expanded ? '' : 'line-clamp-3'}`}>
              {book.description}
            </p>
            {book.description.length > 120 && (
              <button
                onClick={() => setExpanded(!expanded)}
                className="text-xs text-brand-orange hover:text-brand-orange-light mt-1 transition-colors"
              >
                {expanded ? 'Show less' : 'Read more'}
              </button>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
