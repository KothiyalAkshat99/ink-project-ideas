// toko/components/CatatanFormulir0123.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanFormulir0123(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.hint'));
  lines.push(t('toko.summary.action'));
  lines.push(t("toko.form.cta"));
  lines.push("pakai t('toko.list.cta') untuk teks");
  lines.push(t("toko.list.notice"));
  lines.push(t('toko.header.label', { amount: fmtRp(total) }));
  return lines;
}

