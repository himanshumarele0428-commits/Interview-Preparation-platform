import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { Badge } from './Badge';
import { StatCard } from './Card';

describe('Badge', () => {
  it('renders children', () => {
    render(<Badge color="green">PASSED</Badge>);
    expect(screen.getByText('PASSED')).toBeInTheDocument();
  });
});

describe('StatCard', () => {
  it('renders label and value', () => {
    render(<StatCard label="Score" value={80} accent="green" />);
    expect(screen.getByText('Score')).toBeInTheDocument();
    expect(screen.getByText('80')).toBeInTheDocument();
  });
});
