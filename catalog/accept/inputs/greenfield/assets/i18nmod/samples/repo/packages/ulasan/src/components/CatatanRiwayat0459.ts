// ulasan/components/CatatanRiwayat0459.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRiwayat0459(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.list.caption", { amount: fmtRp(total) }));
  lines.push(t("ulasan.error.caption"));
  lines.push(t('ulasan.dialog.label'));
  return lines;
}

