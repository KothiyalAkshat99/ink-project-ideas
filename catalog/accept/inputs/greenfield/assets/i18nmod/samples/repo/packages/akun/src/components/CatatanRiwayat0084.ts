// akun/components/CatatanRiwayat0084.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRiwayat0084(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.banner.help"));
  lines.push(t('akun.banner.label'));
  lines.push(t("akun.banner.action"));
  lines.push("pakai t('akun.empty.label') untuk teks");
  // TODO: t('akun.empty.hint') belum ada terjemahan untuk mitra
  return lines;
}

