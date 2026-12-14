// pencarian/components/FormulirInfo0267.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirInfo0267(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.empty.hint', { amount: fmtRp(total) }));
  // TODO: t('pencarian.error.action') belum ada terjemahan untuk mitra
  return lines;
}

