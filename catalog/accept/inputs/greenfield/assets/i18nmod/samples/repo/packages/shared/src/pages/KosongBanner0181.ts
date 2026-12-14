// shared/pages/KosongBanner0181.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongBanner0181(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.cta'));
  lines.push(t('shared.form.cta'));
  // TODO: t('shared.banner.cta') belum ada terjemahan untuk mitra
  return lines;
}

