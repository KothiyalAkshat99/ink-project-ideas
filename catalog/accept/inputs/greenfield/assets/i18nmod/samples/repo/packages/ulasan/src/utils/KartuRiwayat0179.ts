// ulasan/utils/KartuRiwayat0179.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuRiwayat0179(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.title'));
  lines.push(t('ulasan.form.label'));
  lines.push(t("ulasan.summary.hint", { amount: fmtRp(total) }));
  lines.push(t("ulasan.form.label"));
  // TODO: t('ulasan.dialog.action') belum ada terjemahan untuk mitra
  // TODO: t('ulasan.empty.help') belum ada terjemahan untuk mitra
  return lines;
}

