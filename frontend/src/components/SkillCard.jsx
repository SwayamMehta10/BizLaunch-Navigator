import React from 'react'
import '../styles/neubrutalism.css'

const SkillCard = ({ skillName, result, isExpanded, onToggle }) => {
  const renderContent = () => {
    if (!result.success) {
      return (
        <div className="skill-error">
          <p><strong>Error:</strong> {result.error || 'Failed to retrieve data'}</p>
        </div>
      )
    }

    const data = result.data || {}
    
    // SCORE Mentor results
    if (skillName === 'SCORE Mentors' && data.mentors) {
      return (
        <div className="skill-content">
          <p className="skill-summary">Found {data.count || data.mentors.length} mentor(s)</p>
          <div className="mentors-list">
            {data.mentors.slice(0, isExpanded ? data.mentors.length : 3).map((mentor, idx) => (
              <div key={idx} className="mentor-card">
                <h4 className="mentor-name">{mentor.name}</h4>
                <p className="mentor-location">📍 {mentor.location}</p>
                {mentor.bio && <p className="mentor-bio">{mentor.bio}</p>}
                {mentor.areas_of_expertise && mentor.areas_of_expertise.length > 0 && (
                  <div className="mentor-expertise">
                    <strong>Expertise:</strong> {mentor.areas_of_expertise.join(', ')}
                  </div>
                )}
                <div className="mentor-links">
                  {mentor.profile_url && (
                    <a href={mentor.profile_url} target="_blank" rel="noopener noreferrer" className="mentor-link">
                      View Profile →
                    </a>
                  )}
                  {mentor.mentor_request_url && (
                    <a href={mentor.mentor_request_url} target="_blank" rel="noopener noreferrer" className="mentor-link">
                      Request Mentoring →
                    </a>
                  )}
                </div>
              </div>
            ))}
            {!isExpanded && data.mentors.length > 3 && (
              <button className="expand-btn" onClick={onToggle}>
                Show {data.mentors.length - 3} more...
              </button>
            )}
          </div>
        </div>
      )
    }

    // Business Registration results
    if (skillName === 'Business Registration' && data.forms) {
      return (
        <div className="skill-content">
          <p className="skill-summary">Found {data.total_forms || data.forms.length} form(s)</p>
          {data.matched_entity_type && (
            <p className="entity-type">Entity Type: {data.matched_entity_type}</p>
          )}
          <div className="forms-list">
            {data.forms.slice(0, isExpanded ? data.forms.length : 5).map((form, idx) => (
              <div key={idx} className="form-item">
                <div className="form-header">
                  <span className="form-item-number">{form.item}</span>
                  <h4 className="form-name">{form.name}</h4>
                </div>
                <div className="form-details">
                  {form.fee && <span className="form-fee">Fee: {form.fee}</span>}
                  {form.pdf_link && (
                    <a href={form.pdf_link} target="_blank" rel="noopener noreferrer" className="form-link">
                      📄 PDF
                    </a>
                  )}
                  {form.online_url && (
                    <a href={form.online_url} target="_blank" rel="noopener noreferrer" className="form-link">
                      🌐 Online
                    </a>
                  )}
                </div>
              </div>
            ))}
            {!isExpanded && data.forms.length > 5 && (
              <button className="expand-btn" onClick={onToggle}>
                Show {data.forms.length - 5} more...
              </button>
            )}
          </div>
        </div>
      )
    }

    // Suppliers results
    if (skillName === 'Suppliers' && data.suppliers) {
      return (
        <div className="skill-content">
          <p className="skill-summary">Found {data.count || data.suppliers.length} supplier(s)</p>
          <div className="suppliers-list">
            {data.suppliers.slice(0, isExpanded ? data.suppliers.length : 3).map((supplier, idx) => (
              <div key={idx} className="supplier-card">
                <h4 className="supplier-name">{supplier.company_name}</h4>
                <p className="supplier-location">📍 {supplier.location}</p>
                <p className="supplier-type">Type: {supplier.company_type}</p>
                <div className="supplier-links">
                  {supplier.website_url && (
                    <a href={supplier.website_url} target="_blank" rel="noopener noreferrer" className="supplier-link">
                      Website →
                    </a>
                  )}
                  {supplier.contact_link && (
                    <a href={supplier.contact_link} target="_blank" rel="noopener noreferrer" className="supplier-link">
                      Contact →
                    </a>
                  )}
                </div>
              </div>
            ))}
            {!isExpanded && data.suppliers.length > 3 && (
              <button className="expand-btn" onClick={onToggle}>
                Show {data.suppliers.length - 3} more...
              </button>
            )}
          </div>
        </div>
      )
    }

    // Grants results
    if (skillName === 'Grant Opportunities' && data.grants) {
      return (
        <div className="skill-content">
          <p className="skill-summary">Found {data.count || data.grants.length} grant(s)</p>
          <div className="grants-list">
            {data.grants.slice(0, isExpanded ? data.grants.length : 3).map((grant, idx) => (
              <div key={idx} className="grant-card">
                <h4 className="grant-title">{grant.grant_title}</h4>
                <div className="grant-meta">
                  <span className={`grant-status grant-status-${grant.status?.toLowerCase()}`}>
                    {grant.status}
                  </span>
                  {grant.deadline && (
                    <span className="grant-deadline">
                      🗓️ Deadline: {grant.deadline}
                    </span>
                  )}
                </div>
                {grant.agency && <p className="grant-agency">📋 Agency: {grant.agency}</p>}
                {grant.estimated_low_high && (
                  <p className="grant-amount">💰 Amount: {grant.estimated_low_high}</p>
                )}
                {grant.purpose && <p className="grant-purpose">{grant.purpose}</p>}
                {grant.grant_url && (
                  <a href={grant.grant_url} target="_blank" rel="noopener noreferrer" className="grant-link">
                    View Details →
                  </a>
                )}
              </div>
            ))}
            {!isExpanded && data.grants.length > 3 && (
              <button className="expand-btn" onClick={onToggle}>
                Show {data.grants.length - 3} more...
              </button>
            )}
          </div>
        </div>
      )
    }

    // Safety results
    if (skillName === 'Safety Assessment' && data.location) {
      return (
        <div className="skill-content">
          <p className="skill-summary">Safety Assessment for {data.location}</p>
          <div className="safety-stats">
            <div className="safety-stat">
              <strong>Total Incidents:</strong> {data.total_incidents || 0}
            </div>
            {data.radius && (
              <div className="safety-stat">
                <strong>Radius:</strong> {data.radius} miles
              </div>
            )}
            {data.time_period && (
              <div className="safety-stat">
                <strong>Period:</strong> {data.time_period.days_back} days
              </div>
            )}
          </div>
          {data.top_crime_types && data.top_crime_types.length > 0 && (
            <div className="crime-types">
              <h4>Top Crime Types:</h4>
              <ul>
                {data.top_crime_types.map((crime, idx) => (
                  <li key={idx}>
                    {crime.type}: {crime.count}
                  </li>
                ))}
              </ul>
            </div>
          )}
          {data.crime_map_url && (
            <a href={data.crime_map_url} target="_blank" rel="noopener noreferrer" className="safety-link">
              View Detailed Map →
            </a>
          )}
        </div>
      )
    }

    // Fallback for unknown data structure
    return (
      <div className="skill-content">
        <pre className="skill-raw-data">{JSON.stringify(data, null, 2)}</pre>
      </div>
    )
  }

  return (
    <div className={`skill-card ${result.success ? 'skill-success' : 'skill-error'}`}>
      <div className="skill-header" onClick={onToggle}>
        <h3 className="skill-title">{skillName}</h3>
        <span className="skill-toggle">{isExpanded ? '−' : '+'}</span>
      </div>
      {isExpanded && (
        <div className="skill-body">
          {renderContent()}
        </div>
      )}
    </div>
  )
}

export default SkillCard

