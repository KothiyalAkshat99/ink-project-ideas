// ulasan/components/DialogDialog0096.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDialog0096(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.title'));
  lines.push(t('ulasan.dialog.cta'));
  lines.push(t('ulasan.banner.help', { amount: fmtRp(total) }));
  lines.push(t("ulasan.detail.notice"));
  return lines;
}

