// akun/components/RingkasanKesalahan0348.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKesalahan0348(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.banner.notice') belum ada terjemahan untuk mitra
  lines.push(t("akun.banner.cta"));
  lines.push(tp('akun.count.photos', items.length));
  lines.push(t("akun.banner.caption"));
  return lines;
}

