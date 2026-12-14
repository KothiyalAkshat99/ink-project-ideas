// shared/utils/RiwayatDetail0137.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDetail0137(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.error.cta', { amount: fmtRp(total) }));
  // TODO: t('shared.detail.cta') belum ada terjemahan untuk mitra
  lines.push(t("shared.dialog.note"));
  lines.push(t("shared.summary.action"));
  lines.push(t('shared.detail.help'));
  return lines;
}

