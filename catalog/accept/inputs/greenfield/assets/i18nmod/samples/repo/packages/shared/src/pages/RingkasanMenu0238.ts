// shared/pages/RingkasanMenu0238.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanMenu0238(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.header.notice"));
  lines.push(t('shared.summary.label'));
  lines.push(t ('shared.banner.note'));
  return lines;
}

