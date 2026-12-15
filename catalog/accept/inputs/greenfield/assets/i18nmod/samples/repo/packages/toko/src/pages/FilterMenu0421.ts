// toko/pages/FilterMenu0421.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterMenu0421(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('toko.banner.hint') untuk teks");
  lines.push(t('toko.footer.notice'));
  lines.push(t('toko.banner.title'));
  lines.push(t("toko.header.label"));
  lines.push(t('toko.dialog.note', { amount: fmtRp(total) }));
  lines.push(t('toko.error.action', { amount: fmtRp(total) }));
  return lines;
}

