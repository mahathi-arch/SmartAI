import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import api from '../services/api';
import { Upload, CheckCircle, Cpu } from 'lucide-react';

const ResumeUpload = () => {
    const [file, setFile] = useState(null);
    const [jobRole, setJobRole] = useState('software_engineer');
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);

    const onDrop = useCallback(acceptedFiles => {
        setFile(acceptedFiles[0]);
    }, []);

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: { 'application/pdf': ['.pdf'], 'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'] },
        multiple: false
    });

    const handleUpload = async () => {
        if (!file) return;
        setLoading(true);
        try {
            const formData = new FormData();
            formData.append('resume', file);
            formData.append('job_role', jobRole);

            const res = await api.post('/resume/upload', formData);
            setResult(res.data);
        } catch (err) {
            console.error(err);
            alert('Upload failed');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="container">
            <header style={{ marginBottom: '3rem' }}>
                <h1>Resume Analysis</h1>
                <p style={{ color: 'var(--text-dim)' }}>Upload your resume to extract skills and analyze gaps</p>
            </header>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '2rem' }}>
                <div className="glass" style={{ padding: '2rem' }}>
                    <div style={{ marginBottom: '1.5rem' }}>
                        <label>Target Job Role</label>
                        <select value={jobRole} onChange={(e) => setJobRole(e.target.value)} style={{ marginTop: '0.5rem' }}>
                            <option value="software_engineer">Software Engineer</option>
                            <option value="data_analyst">Data Analyst</option>
                            <option value="ml_engineer">ML Engineer</option>
                            <option value="frontend_developer">Frontend Developer</option>
                            <option value="backend_developer">Backend Developer</option>
                        </select>
                    </div>

                    <div {...getRootProps()} className="glass" style={{ padding: '3rem', textAlign: 'center', border: '2px dashed rgba(255,255,255,0.1)', cursor: 'pointer', transition: 'border-color 0.2s', borderColor: isDragActive ? 'var(--primary)' : 'rgba(255,255,255,0.1)' }}>
                        <input {...getInputProps()} />
                        <Upload size={48} color={isDragActive ? 'var(--primary)' : 'var(--text-dim)'} style={{ marginBottom: '1rem' }} />
                        {file ? <p>{file.name}</p> : <p>Drag & drop resume, or click to select</p>}
                        <p style={{ fontSize: '0.75rem', color: 'var(--text-dim)', marginTop: '0.5rem' }}>PDF or DOCX (Max 5MB)</p>
                    </div>

                    <button onClick={handleUpload} disabled={!file || loading} className="btn btn-primary" style={{ width: '100%', marginTop: '2rem', padding: '1rem', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '0.5rem' }}>
                        {loading ? <Cpu className="animate-spin" /> : <Upload size={20} />}
                        {loading ? 'Processing...' : 'Upload & Analyze'}
                    </button>
                </div>

                {result && (
                    <div className="glass" style={{ padding: '2rem' }}>
                        <h3 style={{ marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                            <CheckCircle color="var(--accent)" /> Analysis Results
                        </h3>

                        <div style={{ marginBottom: '2rem' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                                <span style={{ color: 'var(--text-dim)' }}>Readiness Score</span>
                                <span style={{ fontWeight: 'bold', color: 'var(--primary)' }}>{result.gap_analysis.gap_score}%</span>
                            </div>
                            <div style={{ width: '100%', height: '8px', background: 'rgba(255,255,255,0.1)', borderRadius: '4px' }}>
                                <div style={{ width: `${result.gap_analysis.gap_score}%`, height: '100%', background: 'var(--primary)', borderRadius: '4px' }}></div>
                            </div>
                        </div>

                        <h4 style={{ marginBottom: '1rem' }}>Extracted Skills</h4>
                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', marginBottom: '2rem' }}>
                            {result.resume.skills?.map((skill, i) => (
                                <span key={i} style={{ padding: '0.25rem 0.75rem', background: 'rgba(99, 102, 241, 0.2)', border: '1px solid var(--primary)', borderRadius: '2rem', fontSize: '0.875rem' }}>{skill}</span>
                            ))}
                        </div>

                        <h4 style={{ marginBottom: '1rem' }}>Missing Skills</h4>
                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                            {result.gap_analysis.missing_skills.map((skill, i) => (
                                <span key={i} style={{ padding: '0.25rem 0.75rem', background: 'rgba(239, 68, 68, 0.1)', border: '1px solid var(--danger)', borderRadius: '2rem', fontSize: '0.875rem', color: '#fca5a5' }}>{skill}</span>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default ResumeUpload;
