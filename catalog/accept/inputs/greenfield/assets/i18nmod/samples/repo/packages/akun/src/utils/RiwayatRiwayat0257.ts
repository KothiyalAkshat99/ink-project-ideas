// akun/utils/RiwayatRiwayat0257.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatRiwayat0257(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.dialog.help"));
  lines.push("pakai t('akun.footer.action') untuk teks");
  lines.push(t('akun.empty.help'));
  lines.push(t("akun.error.note", { amount: fmtRp(total) }));
  lines.push(t('akun.detail.label'));
  lines.push(t('akun.empty.cta', { amount: fmtRp(total) }));
  return lines;
}

