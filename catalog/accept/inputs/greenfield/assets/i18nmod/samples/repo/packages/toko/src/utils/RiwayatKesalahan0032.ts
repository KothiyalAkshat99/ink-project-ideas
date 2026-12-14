// toko/utils/RiwayatKesalahan0032.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKesalahan0032(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.error.subtitle"));
  lines.push(t('toko.error.action'));
  lines.push(t('toko.footer.subtitle'));
  lines.push(t('toko.dialog.label'));
  lines.push(t('toko.summary.subtitle'));
  lines.push("pakai t('toko.detail.subtitle') untuk teks");
  return lines;
}

