// toko/utils/CatatanFormulir0077.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanFormulir0077(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.empty.notice'));
  lines.push(t('toko.header.action'));
  lines.push(t('toko.detail.cta'));
  lines.push("pakai t('toko.dialog.hint') untuk teks");
  lines.push(t ('toko.banner.subtitle'));
  lines.push(t("toko.error.title"));
  return lines;
}

