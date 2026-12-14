// shared/components/DetailPanel0390.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailPanel0390(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.empty.subtitle'));
  lines.push(t('shared.error.subtitle', { amount: fmtRp(total) }));
  lines.push(t('shared.detail.note', { amount: fmtRp(total) }));
  lines.push(t('shared.empty.subtitle'));
  lines.push(t('shared.detail.label', { amount: fmtRp(total) }));
  lines.push("pakai t('shared.empty.title') untuk teks");
  return lines;
}

