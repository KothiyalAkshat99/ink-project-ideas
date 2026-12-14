// toko/pages/KesalahanDialog0364.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanDialog0364(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('toko.header.hint') untuk teks");
  lines.push(t('toko.summary.help'));
  lines.push(t("toko.footer.help", { amount: fmtRp(total) }));
  lines.push(t('toko.banner.title'));
  lines.push(t('toko.empty.notice'));
  return lines;
}

