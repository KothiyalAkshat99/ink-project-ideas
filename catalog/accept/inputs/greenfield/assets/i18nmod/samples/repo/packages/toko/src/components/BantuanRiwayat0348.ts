// toko/components/BantuanRiwayat0348.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanRiwayat0348(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.form.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push("pakai t('toko.summary.caption') untuk teks");
  lines.push(t("toko.footer.title"));
  return lines;
}

