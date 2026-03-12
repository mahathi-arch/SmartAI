import React, { useState, useEffect } from 'react';
import api from '../services/api';
import { BookOpen, ExternalLink, CheckCircle } from 'lucide-react';

const Roadmap = () => {
    const [roadmap, setRoadmap] = useState(null);
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        const fetchRoadmap = async () => {
            try {
                const res = await api.get('/roadmap');
                setRoadmap(res.data);
            } catch (err) {
                console.error(err);
            }
        };
        fetchRoadmap();
    }, []);

    const generateNewRoadmap = async () => {
        setLoading(true);
        try {
            const res = await api.post('/roadmap/generate', {});
            setRoadmap(res.data);
        } catch (err) {
            console.error(err);
            alert('Failed to generate roadmap');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="container" style={{ padding: '3rem 2rem' }}>
            <header style={{ marginBottom: '4rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                    <h1 className="text-gradient" style={{ fontSize: '3rem', marginBottom: '1rem' }}>Learning Strategy</h1>
                    <p style={{ color: 'var(--text-dim)', fontSize: '1.2rem' }}>4-week structured plan to bridge your skill gaps</p>
                </div>
                {!roadmap && (
                    <button onClick={generateNewRoadmap} disabled={loading} className="btn btn-primary" style={{ padding: '1rem 2.5rem' }}>
                        {loading ? 'Analyzing Skills...' : 'Construct Roadmap'}
                    </button>
                )}
            </header>

            {!roadmap ? (
                <div className="glass" style={{ padding: '6rem', textAlign: 'center', border: '1px dashed var(--glass-border)' }}>
                    <BookOpen size={80} color="var(--primary)" style={{ marginBottom: '2.5rem', opacity: 0.5 }} />
                    <h3 style={{ fontSize: '2rem', marginBottom: '1rem' }}>Ecosystem Ready</h3>
                    <p style={{ color: 'var(--text-dim)', marginBottom: '3rem', fontSize: '1.1rem' }}>Complete your resume analysis first to initialize your personalized learning path.</p>
                    <button onClick={generateNewRoadmap} disabled={loading} className="btn btn-primary" style={{ padding: '1.25rem 3.5rem' }}>Generate Strategy</button>
                </div>
            ) : (
                <div style={{ position: 'relative' }}>
                    <div style={{ position: 'absolute', left: '26px', top: '0', bottom: '0', width: '2px', background: 'linear-gradient(to bottom, var(--primary), transparent)' }}></div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '4rem' }}>
                        {[1, 2, 3, 4].map(week => (
                            <div key={week} style={{ display: 'flex', gap: '3rem', position: 'relative' }}>
                                <div style={{ width: '54px', height: '54px', background: '#020617', border: '3px solid var(--primary)', borderRadius: '50%', display: 'flex', justifyContent: 'center', alignItems: 'center', fontSize: '1.5rem', fontWeight: '900', color: 'var(--primary)', zIndex: 1, boxShadow: '0 0 25px var(--primary-glow)' }}>
                                    {week}
                                </div>
                                <div className="glass" style={{ flex: 1, padding: '2.5rem', background: 'rgba(255,255,255,0.01)' }}>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                                        <h3 style={{ color: 'white', fontSize: '1.5rem' }}>
                                            Week {week}: {
                                                week === 1 ? `Core ${roadmap.jobRole || ''} Foundations` :
                                                    week === 2 ? `Advanced ${roadmap.jobRole || ''} Engineering` :
                                                        week === 3 ? 'Architecture & Scaling' :
                                                            'Final Prep & Testing'
                                            }
                                        </h3>
                                        <div className="glass" style={{ padding: '0.5rem 1rem', background: 'rgba(255,255,255,0.05)', fontSize: '0.875rem', color: 'var(--text-dim)' }}>
                                            PHASE 0{week}
                                        </div>
                                    </div>

                                    <div style={{ marginBottom: '2rem' }}>
                                        <p style={{ fontSize: '1.1rem', color: 'var(--text-dim)', lineHeight: '1.8' }}>
                                            {
                                                week === 1 ? `Mastering the specialized fundamentals of ${roadmap.jobRole}.` :
                                                    week === 2 ? `Deep dive into high-performance ${roadmap.jobRole} systems.` :
                                                        week === 3 ? `Scaling and orchestrating ${roadmap.jobRole} environments.` :
                                                            `Simulated ${roadmap.jobRole} interviews and final polish.`
                                            }
                                        </p>
                                    </div>

                                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.5rem' }}>
                                        {/* Filter topics for current week and map them */}
                                        {roadmap.topics && roadmap.topics.filter(t => t.week === week).length > 0 ? (
                                            roadmap.topics
                                                .filter(t => t.week === week)
                                                .map((topic, idx) => (
                                                    <div
                                                        key={idx}
                                                        className="glass roadmap-item"
                                                        onClick={() => window.open(`https://www.google.com/search?q=${encodeURIComponent(topic.title + ' ' + (roadmap.jobRole || ''))}`, '_blank')}
                                                        style={{
                                                            background: 'rgba(255,255,255,0.02)',
                                                            padding: '1.25rem',
                                                            display: 'flex',
                                                            alignItems: 'center',
                                                            gap: '1rem',
                                                            border: '1px solid rgba(255,255,255,0.05)',
                                                            cursor: 'pointer'
                                                        }}
                                                    >
                                                        <div style={{
                                                            background: idx % 2 === 0 ? 'var(--accent-glow)' : 'var(--primary-glow)',
                                                            padding: '0.5rem',
                                                            borderRadius: '0.5rem'
                                                        }}>
                                                            {idx % 2 === 0 ? <CheckCircle size={20} color="var(--accent)" /> : <BookOpen size={20} color="var(--primary)" />}
                                                        </div>
                                                        <span style={{ fontWeight: '500' }}>{topic.title}</span>
                                                        <ExternalLink size={16} color="var(--text-dim)" style={{ marginLeft: 'auto', opacity: 0.5 }} />
                                                    </div>
                                                ))
                                        ) : (
                                            <>
                                                <div className="glass roadmap-item" style={{ background: 'rgba(255,255,255,0.02)', padding: '1.25rem', display: 'flex', alignItems: 'center', gap: '1rem', border: 'none', opacity: 0.6 }}>
                                                    <div style={{ background: 'var(--accent-glow)', padding: '0.5rem', borderRadius: '0.5rem' }}>
                                                        <CheckCircle size={20} color="var(--accent)" />
                                                    </div>
                                                    <span style={{ fontWeight: '500' }}>Mastering Core Patterns</span>
                                                    <ExternalLink size={16} color="var(--text-dim)" style={{ marginLeft: 'auto', opacity: 0.5 }} />
                                                </div>
                                                <div className="glass roadmap-item" style={{ background: 'rgba(255,255,255,0.02)', padding: '1.25rem', display: 'flex', alignItems: 'center', gap: '1rem', border: 'none', opacity: 0.6 }}>
                                                    <div style={{ background: 'var(--primary-glow)', padding: '0.5rem', borderRadius: '0.5rem' }}>
                                                        <BookOpen size={20} color="var(--primary)" />
                                                    </div>
                                                    <span style={{ fontWeight: '500' }}>Architecture Deep Dive</span>
                                                    <ExternalLink size={16} color="var(--text-dim)" style={{ marginLeft: 'auto', opacity: 0.5 }} />
                                                </div>
                                            </>
                                        )}
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>

                    <div className="glass" style={{ marginTop: '5rem', padding: '3rem', border: '1px solid var(--primary-glow)', background: 'rgba(99, 102, 241, 0.03)' }}>
                        <h3 className="text-gradient" style={{ fontSize: '1.75rem', marginBottom: '2rem' }}>AI Detailed Syllabus</h3>
                        <pre style={{ whiteSpace: 'pre-wrap', color: 'var(--text-dim)', fontSize: '1rem', lineHeight: '2', fontFamily: 'var(--font-inter)' }}>
                            {roadmap.content}
                        </pre>
                    </div>
                </div>
            )}
        </div>
    );
};

export default Roadmap;
