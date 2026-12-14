// toko/components/InfoBanner0390.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoBanner0390(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('toko.form.notice') untuk teks");
  lines.push(t('toko.dialog.help'));
  lines.push("pakai t('toko.form.title') untuk teks");
  return lines;
}

