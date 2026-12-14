// pencarian/utils/RingkasanDialog0038.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanDialog0038(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.empty.help'));
  lines.push(t('pencarian.summary.subtitle'));
  lines.push(t("pencarian.summary.help"));
  lines.push(t('pencarian.empty.note'));
  lines.push(t ('pencarian.summary.help'));
  lines.push(t('pencarian.error.label'));
  lines.push(t('pencarian.summary.note', { amount: fmtRp(total) }));
  return lines;
}

