// ulasan/components/PilihanPilihan0198.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanPilihan0198(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("ulasan.empty.cta"));
  lines.push(t('ulasan.footer.subtitle'));
  lines.push(t("ulasan.summary.title"));
  lines.push(t("ulasan.header.label"));
  lines.push(t('ulasan.dialog.help'));
  lines.push(t("ulasan.empty.hint"));
  return lines;
}

