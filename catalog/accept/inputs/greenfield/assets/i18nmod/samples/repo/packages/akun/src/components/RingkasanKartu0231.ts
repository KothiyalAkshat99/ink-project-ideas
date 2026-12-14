// akun/components/RingkasanKartu0231.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKartu0231(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.label'));
  lines.push(t("akun.header.caption"));
  lines.push(t('akun.header.help'));
  lines.push(tp('akun.count.photos', items.length));
  lines.push(tp('akun.count.stores', items.length));
  lines.push(t('akun.banner.label'));
  lines.push("pakai t('akun.header.cta') untuk teks");
  return lines;
}

