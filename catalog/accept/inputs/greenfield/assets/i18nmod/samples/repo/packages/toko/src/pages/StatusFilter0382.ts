// toko/pages/StatusFilter0382.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusFilter0382(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.dialog.subtitle", { amount: fmtRp(total) }));
  lines.push("pakai t('toko.summary.caption') untuk teks");
  lines.push(t('toko.dialog.help'));
  lines.push("pakai t('toko.empty.notice') untuk teks");
  return lines;
}

