import React from 'react';

interface CompanyInfoProps {
  description: string;
  sector: string;
  industry: string;
  website: string;
}

const CompanyInfo: React.FC<CompanyInfoProps> = ({ description, sector, industry, website }) => {
  return (
    <div className="glass-panel rounded-xl p-6 h-full">
      <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-4">Company Overview</h3>

      <div className="space-y-4">
        <div className="grid grid-cols-2 gap-4">
            <div className="bg-white/5 rounded-lg p-3">
                <div className="text-xs text-gray-500 mb-1">Sector</div>
                <div className="text-sm font-medium text-white">{sector}</div>
            </div>
            <div className="bg-white/5 rounded-lg p-3">
                <div className="text-xs text-gray-500 mb-1">Industry</div>
                <div className="text-sm font-medium text-white">{industry}</div>
            </div>
        </div>

        <div>
            <div className="text-xs text-gray-500 mb-2">Description</div>
            <p className="text-sm text-gray-300 leading-relaxed line-clamp-6">
                {description}
            </p>
        </div>

        {website && (
             <a
                href={website}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-block text-xs text-neon-blue hover:text-white transition-colors"
             >
                Visit Website &rarr;
             </a>
        )}
      </div>
    </div>
  );
};

export default CompanyInfo;
