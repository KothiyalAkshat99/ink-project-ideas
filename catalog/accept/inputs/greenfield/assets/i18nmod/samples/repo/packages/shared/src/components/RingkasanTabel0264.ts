// shared/components/RingkasanTabel0264.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTabel0264(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.empty.title'));
  lines.push(t('shared.error.subtitle'));
  lines.push(t("shared.error.hint"));
  lines.push(t("shared.header.caption"));
  return lines;
}

