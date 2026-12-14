// toko/pages/RiwayatDialog0286.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDialog0286(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.error.note"));
  lines.push(t('toko.summary.action'));
  // TODO: t('toko.summary.note') belum ada terjemahan untuk mitra
  lines.push("pakai t('toko.header.cta') untuk teks");
  lines.push(t('toko.empty.cta', { amount: fmtRp(total) }));
  return lines;
}

