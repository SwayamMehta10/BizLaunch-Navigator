import React, { useState } from 'react'
import SkillCard from './SkillCard'
import '../styles/neubrutalism.css'

const ResultsDisplay = ({ results }) => {
  const [expandedSkills, setExpandedSkills] = useState(new Set())

  if (!results || Object.keys(results.results || {}).length === 0) {
    if (results?.follow_up_questions?.length > 0) {
      return (
        <div className="results-container">
          <div className="follow-up-section">
            <h2 className="section-title">Need More Information</h2>
            <ul className="follow-up-list">
              {results.follow_up_questions.map((question, idx) => (
                <li key={idx} className="follow-up-item">{question}</li>
              ))}
            </ul>
          </div>
        </div>
      )
    }
    return null
  }

  const toggleSkill = (skillName) => {
    const newExpanded = new Set(expandedSkills)
    if (newExpanded.has(skillName)) {
      newExpanded.delete(skillName)
    } else {
      newExpanded.add(skillName)
    }
    setExpandedSkills(newExpanded)
  }

  const skillNames = {
    score_mentor: 'SCORE Mentors',
    cal_business: 'Business Registration',
    thomasnet: 'Suppliers',
    grants: 'Grant Opportunities',
    safety: 'Safety Assessment'
  }

  return (
    <div className="results-container">
      <h2 className="section-title">Results</h2>
      <div className="skills-grid">
        {Object.entries(results.results).map(([skillName, result]) => (
          <SkillCard
            key={skillName}
            skillName={skillNames[skillName] || skillName}
            result={result}
            isExpanded={expandedSkills.has(skillName)}
            onToggle={() => toggleSkill(skillName)}
          />
        ))}
      </div>
      {results.follow_up_questions && results.follow_up_questions.length > 0 && (
        <div className="follow-up-section">
          <h3 className="follow-up-title">Additional Questions</h3>
          <ul className="follow-up-list">
            {results.follow_up_questions.map((question, idx) => (
              <li key={idx} className="follow-up-item">{question}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

export default ResultsDisplay

